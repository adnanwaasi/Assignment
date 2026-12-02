# Assignment 2: Analyse a Database Export

**Track:** Claude Code in Practice · Non-Interactive Mode · Intermediate

Problem statement: see [Day 5 README](../README.md#assignment-2).

```bash
scripts/analyse-export.sh test-data.csv      # writes analysis-report.md
```

## Submission

| Required | File |
|----------|------|
| The script (executable) | [`scripts/analyse-export.sh`](scripts/analyse-export.sh) |
| Synthetic CSV with deliberate anomalies | [`test-data.csv`](test-data.csv) |
| Report generated from that CSV | [`analysis-report.md`](analysis-report.md) |

### The Claude invocation

```bash
claude --print "$PROMPT" \
  --max-turns 1 \
  --output-format text \
  < "$CSV" > "$TMP_OUT" 2> "$TMP_ERR"
```

The CSV is piped on stdin and becomes Claude's context, and `--print` carries the instruction. `--max-turns 1` keeps it to a single answer with no tool use, and `--output-format text` returns plain Markdown that is ready to save.

## How the script works

1. **Validate input.** It checks for exactly one CSV argument (an output path is optional), that the file exists, is readable and isn't empty, and that the `claude` CLI is installed.
2. **Build the prompt.** The prompt asks Claude to find nulls in required fields, out-of-range values (age 0-120, score 0-100), duplicate IDs and malformed emails. It requires Markdown with **exactly three headings**: `## 1. Suspicious Rows` (a table), `## 2. Data Quality Summary` (one paragraph) and `## 3. Top Anomalies` (up to five, numbered). It also defines "Row N" as the Nth data row, so row references are unambiguous.
3. **Invoke Claude.** Output goes to a temp file first, so a failed run never overwrites a good report.
4. **Fail loudly.** If `claude` exits non-zero, the script prints `Claude invocation failed (exit code N)` plus Claude's own error message on **stderr** and exits `1`. It also refuses to write a report that is empty or missing any of the three sections.
5. **Write the report.** On success the temp file is moved to `analysis-report.md` and the script exits `0`.

| Exit code | Meaning |
|-----------|---------|
| `0` | Report written |
| `1` | Claude invocation failed, or the response was empty or missing a section |
| `2` | Usage error: no argument, or the CSV is missing, unreadable or empty |
| `127` | `claude` CLI not installed |

## Deliberate anomalies in `test-data.csv`

| Row | id | Anomaly | In report? |
|-----|----|---------|------------|
| 3 | 3 | Blank `email` | ✅ |
| 5 | 5 | `age` = `-5` | ✅ |
| 7 | 4 | Duplicate `id` (same as Row 4) | ✅ |
| 8 | 8 | `score` = `150` (above 100) | ✅ |
| 9 | 9 | Email with no `@` | ✅ |

The first three are the ones the hint asks for. The other two are extras to check that the range and format rules work.

## Checklist

- [x] `scripts/analyse-export.sh` exists, is executable (mode `100755` in git), and takes the CSV path as its argument
- [x] Claude is invoked with `--print`, `--max-turns 1` and `--output-format text`
- [x] `analysis-report.md` contains all three sections (the script checks this before writing)
- [x] The report identifies every deliberate anomaly, with row references
- [x] Exits `0` on success and non-zero on Claude failure, with a diagnostic on stderr

## Testing

These script paths were exercised:

| Case | Result |
|------|--------|
| No argument / missing file / empty file | exit `2` with a message on stderr |
| Real `claude` that fails (not signed in) | exit `1`, `Claude invocation failed (exit code 1)` and Claude's own error on stderr, no report written |
| `claude` stub that checks for all three flags and returns a valid report | exit `0`, `analysis-report.md` written |
| `claude` stub that returns only one section | exit `1`, no report written |
| `claude` not on `PATH` | exit `127` |

> **About the sample report:** Claude Code couldn't sign in from the environment where this was built, so `analysis-report.md` was written by Claude answering the script's exact prompt for `test-data.csv`, not by a live run of the script. To regenerate it on your machine:
>
> ```bash
> chmod +x scripts/analyse-export.sh
> scripts/analyse-export.sh test-data.csv
> echo "exit: $?"
> ```
