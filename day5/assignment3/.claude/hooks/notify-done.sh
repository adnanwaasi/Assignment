#!/usr/bin/env bash
# Stop hook: tell the developer Claude has finished responding.
# macOS → Notification Centre, Linux → notify-send, Windows (Git Bash) → PowerShell toast, else terminal bell.
# Always exits 0 so it never blocks Claude from stopping.

exec 2>/dev/null
cat >/dev/null   # consume the hook JSON on stdin

TITLE="Claude Code"
MSG="Finished in $(basename "${CLAUDE_PROJECT_DIR:-$PWD}")"

if command -v osascript >/dev/null 2>&1; then
  osascript -e "display notification \"$MSG\" with title \"$TITLE\" sound name \"Glass\""
elif command -v notify-send >/dev/null 2>&1; then
  notify-send "$TITLE" "$MSG"
elif command -v powershell.exe >/dev/null 2>&1; then
  powershell.exe -NoProfile -Command "[console]::beep(880,200)" >/dev/null
else
  printf '\a' > /dev/tty
fi

exit 0
