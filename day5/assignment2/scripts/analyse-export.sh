#!/usr/bin/env bash
# analyse-export.sh: run a data quality analysis on a CSV export with Claude Code
# (non-interactive mode) and write the result to analysis-report.md.
#
# Usage:   scripts/analyse-export.sh <path/to/export.csv> [output.md]
# Output:  analysis-report.md in the current directory (or the optional 2nd argument)
# Exit:    0  report written
#          1  Claude invocation failed, or the response was empty or incomplete
#          2  bad usage / CSV missing, unreadable or empty
#        127  claude CLI not installed

set -euo pipefail

die() { local code=$1; shift; echo "analyse-export: error: $*" >&2; exit "$code"; }

# ---- 1. Validate input -------------------------------------------------------
[ $# -ge 1 ] && [ $# -le 2 ] || die 2 "usage: $0 <path/to/export.csv> [output.md]"
CSV=$1
OUTPUT=${2:-analysis-report.md}

[ -f "$CSV" ] || die 2 "file not found: $CSV"
[ -r "$CSV" ] || die 2 "file is not readable: $CSV"
[ -s "$CSV" ] || die 2 "file is empty: $CSV"
command -v claude >/dev/null 2>&1 || die 127 "the 'claude' CLI is not on PATH (install Claude Code first)"

# ---- 2. The analysis prompt (the piped CSV is Claude's context) -------------
read -r -d '' PROMPT <<'EOF' || true
You are a data quality analyst. The CSV export from our local development
database is provided on stdin. Its first line is the header.

Row numbering: "Row N" means the Nth data row (the header is not counted).
Always give the row number AND the record's id, e.g. "Row 3 (id 3)".

Analyse it for data quality issues:
- nulls or blanks in required fields (every column is required),
- values outside expected ranges (age must be 0-120, score must be 0-100),
- duplicate IDs (id must be unique),
- malformed values (e.g. an email without "@").

Respond in Markdown ONLY, with exactly these three sections and headings,
in this order, and nothing before the first heading or after the last section:

## 1. Suspicious Rows
A Markdown table with columns: Row | id | Column | Value | Issue.
One line per problem found. Write an empty value as "(blank)".

## 2. Data Quality Summary
One paragraph: how many data rows were checked, how many have problems,
which kinds of problems appear, and an overall verdict on whether the
export is safe to use as-is.

## 3. Top Anomalies
A numbered list of up to five of the most important anomalies, most severe
first. Each item names the row reference, explains why it is a problem,
and suggests a fix.
EOF

# ---- 3. Invoke Claude in non-interactive mode --------------------------------
# Write to temp files first, so a failed run never overwrites a previous report.
TMP_OUT=$(mktemp)
TMP_ERR=$(mktemp)
trap 'rm -f "$TMP_OUT" "$TMP_ERR"' EXIT

set +e
claude --print "$PROMPT" \
  --max-turns 1 \
  --output-format text \
  < "$CSV" > "$TMP_OUT" 2> "$TMP_ERR"
STATUS=$?
set -e

if [ "$STATUS" -ne 0 ]; then
  echo "analyse-export: error: Claude invocation failed (exit code $STATUS)" >&2
  # Claude's own message can land on stdout or stderr: show both.
  cat "$TMP_ERR" "$TMP_OUT" | sed '/^[[:space:]]*$/d; s/^/  claude: /' >&2
  exit 1
fi

[ -s "$TMP_OUT" ] || die 1 "Claude returned an empty response"

# ---- 4. Check the report has all three sections ------------------------------
for heading in "## 1. Suspicious Rows" "## 2. Data Quality Summary" "## 3. Top Anomalies"; do
  grep -qF "$heading" "$TMP_OUT" || die 1 "Claude's response is missing the section '$heading' (nothing written)"
done

chmod 644 "$TMP_OUT"
mv "$TMP_OUT" "$OUTPUT"
echo "analyse-export: report written to $OUTPUT"
