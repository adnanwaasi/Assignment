#!/usr/bin/env bash
# PostToolUse (Write|Edit|MultiEdit): run Prettier on the file Claude just changed.
# Silent and always exits 0: formatting must never break a session.

exec 2>/dev/null

INPUT=$(cat)
if command -v jq >/dev/null 2>&1; then
  FILE=$(printf '%s' "$INPUT" | jq -r '.tool_input.file_path // empty')
else
  FILE=$(printf '%s' "$INPUT" | python3 -c 'import json,sys; print((json.load(sys.stdin).get("tool_input") or {}).get("file_path",""))')
fi

[ -n "$FILE" ] && [ -f "$FILE" ] || exit 0

case "$FILE" in
  *.ts|*.tsx|*.js|*.jsx|*.mjs|*.cjs|*.json|*.css|*.scss|*.md|*.html|*.yml|*.yaml) ;;
  *) exit 0 ;;
esac

cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

# Use the project's own Prettier only (no network install). Skip quietly if it's missing.
if [ -x node_modules/.bin/prettier ]; then
  node_modules/.bin/prettier --write --log-level silent "$FILE" >/dev/null
fi

exit 0
