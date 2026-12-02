#!/usr/bin/env bash
# PreToolUse (Bash): block destructive commands anywhere in the command line.
# Permission deny rules match on the start of a command, so "cd x && rm -rf y" or
# "psql -c 'DROP TABLE users'" could slip past them. This hook checks the whole string.
#
# Exit 2 = block the tool call; the stderr message is shown to Claude.

INPUT=$(cat)
if command -v jq >/dev/null 2>&1; then
  CMD=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty' 2>/dev/null)
else
  CMD=$(printf '%s' "$INPUT" | python3 -c 'import json,sys; print((json.load(sys.stdin).get("tool_input") or {}).get("command",""))' 2>/dev/null)
fi

[ -n "$CMD" ] || exit 0

# rm with both -r/-R and -f in any order or form: rm -rf, rm -fr, rm -r -f, rm --recursive --force
if printf '%s' "$CMD" | grep -Eq '(^|[^[:alnum:]_])rm[[:space:]]+([^;&|]*[[:space:]])?(-[[:alpha:]]*[rR][[:alpha:]]*f|-[[:alpha:]]*f[[:alpha:]]*[rR]|-[rR]([[:space:]]+[^;&|]*)?[[:space:]]-f|-f([[:space:]]+[^;&|]*)?[[:space:]]-[rR]|--recursive[^;&|]*--force|--force[^;&|]*--recursive)'; then
  echo "Blocked by project hook: recursive force delete (rm -rf) is not allowed. Delete specific files, or ask a human." >&2
  exit 2
fi

# SQL DROP (DROP TABLE / DATABASE / SCHEMA / ...), any case
if printf '%s' "$CMD" | grep -Eiq '(^|[^[:alnum:]_])drop[[:space:]]+(table|database|schema|index|view|column|user|role)([^[:alnum:]_]|$)'; then
  echo "Blocked by project hook: SQL DROP statements are not allowed. Write a migration in db/migrations/ and ask for review." >&2
  exit 2
fi

exit 0
