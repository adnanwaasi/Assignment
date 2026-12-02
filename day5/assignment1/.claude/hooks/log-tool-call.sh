#!/usr/bin/env bash
# PostToolUse hook: append one line per Claude Code tool call to .claude/activity.log
#
# Claude Code sends the tool context as JSON on stdin, e.g.
#   {"tool_name":"Write","tool_input":{"file_path":"/repo/app.js", ...}, "cwd":"/repo", ...}
#
# Log format (one entry per line):
#   <ISO-8601 timestamp> | <tool name> | <relevant parameter>
#
# The hook must never break a session, so all errors are silenced and it always exits 0.

exec 2>/dev/null

INPUT=$(cat)

# Project root: Claude Code sets CLAUDE_PROJECT_DIR; fall back to the payload's cwd, then $PWD.
PROJECT_DIR="${CLAUDE_PROJECT_DIR:-}"

if command -v jq >/dev/null 2>&1; then
  TOOL=$(printf '%s' "$INPUT" | jq -r '.tool_name // "unknown"')
  [ -z "$PROJECT_DIR" ] && PROJECT_DIR=$(printf '%s' "$INPUT" | jq -r '.cwd // empty')
  # Pick the parameter that best describes what the tool touched.
  PARAM=$(printf '%s' "$INPUT" | jq -r '
    .tool_input as $i
    | if   .tool_name == "Bash"        then $i.command
      elif $i.file_path                then $i.file_path        # Write, Edit, MultiEdit, Read
      elif $i.notebook_path            then $i.notebook_path    # NotebookEdit
      elif $i.pattern                  then $i.pattern          # Glob, Grep
      elif $i.url                      then $i.url              # WebFetch
      elif $i.query                    then $i.query            # WebSearch
      else "-" end
    // "-"')
else
  # No jq available: use Python for the same extraction.
  IFS=$'\t' read -r TOOL PAYLOAD_CWD PARAM < <(printf '%s' "$INPUT" | python3 -c '
import json, sys
try:
    d = json.load(sys.stdin)
except Exception:
    d = {}
i = d.get("tool_input") or {}
t = d.get("tool_name", "unknown")
if t == "Bash":
    p = i.get("command")
else:
    p = next((i[k] for k in ("file_path", "notebook_path", "pattern", "url", "query") if i.get(k)), None)
p = " ".join(str(p or "-").split())
print(t, d.get("cwd") or "-", p, sep="\t")
')
  [ -z "$PROJECT_DIR" ] && [ "$PAYLOAD_CWD" != "-" ] && PROJECT_DIR="$PAYLOAD_CWD"
fi

PROJECT_DIR="${PROJECT_DIR:-$PWD}"
CLAUDE_DIR="$PROJECT_DIR/.claude"
LOG_FILE="$CLAUDE_DIR/activity.log"

# Create .claude/hooks/ and the log file if they don't exist yet.
mkdir -p "$CLAUDE_DIR/hooks"
touch "$LOG_FILE"

# Keep each entry on one line (multi-line Bash commands are flattened).
PARAM=$(printf '%s' "${PARAM:--}" | tr '\n\r\t' '   ')
TIMESTAMP=$(date '+%Y-%m-%dT%H:%M:%S%z')

printf '%s | %s | %s\n' "$TIMESTAMP" "${TOOL:-unknown}" "$PARAM" >> "$LOG_FILE"

exit 0
