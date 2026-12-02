# Assignment 1: Write a Logging Hook

**Track:** Claude Code in Practice · Hooks · Easy

Problem statement: see [Day 5 README](../README.md#assignment-1).

## Submission

| Required | File |
|----------|------|
| Project settings with the `PostToolUse` hook | [`.claude/settings.json`](.claude/settings.json) |
| The hook script (executable, reads stdin) | [`.claude/hooks/log-tool-call.sh`](.claude/hooks/log-tool-call.sh) |
| Log from a test session (at least 4 entries) | [`.claude/activity.log`](.claude/activity.log) |

### `.claude/settings.json`

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/log-tool-call.sh"
          }
        ]
      }
    ]
  }
}
```

- **No `matcher`:** the entry has no `matcher` key, so the hook runs after **every** tool call.
- **`$CLAUDE_PROJECT_DIR`:** Claude Code sets this to the project root, so the script is found even after Claude `cd`s into a subfolder. The quotes protect paths that contain spaces. A plain relative path (`.claude/hooks/log-tool-call.sh`) also works if Claude stays in the project root.

### `.claude/activity.log` format

```
<timestamp> | <tool name> | <relevant parameter>
```

```
2026-12-02T16:35:21+0530 | Write | /tmp/ht/proj/hello.txt
2026-12-02T16:35:22+0530 | Read | /tmp/ht/proj/hello.txt
2026-12-02T16:35:23+0530 | Edit | /tmp/ht/proj/hello.txt
2026-12-02T16:35:24+0530 | Bash | ls -la && cat hello.txt
2026-12-02T16:35:25+0530 | Glob | **/*.txt
2026-12-02T16:35:26+0530 | TodoWrite | -
```

## How the script works

1. **Read stdin:** `INPUT=$(cat)` captures the JSON Claude Code sends (`tool_name`, `tool_input`, `tool_response`, `cwd`, …).
2. **Extract fields with `jq`:** `tool_name`, plus one "relevant parameter" chosen by tool:

   | Tool | Logged parameter |
   |------|------------------|
   | `Bash` | `tool_input.command` |
   | `Write`, `Edit`, `MultiEdit`, `Read` | `tool_input.file_path` |
   | `NotebookEdit` | `tool_input.notebook_path` |
   | `Glob`, `Grep` | `tool_input.pattern` |
   | `WebFetch` / `WebSearch` | `tool_input.url` / `tool_input.query` |
   | anything else | `-` |

   If `jq` isn't installed, the script does the same extraction with `python3`.
3. **Create what's missing:** `mkdir -p .claude/hooks` and `touch .claude/activity.log`, so a fresh project works on the first tool call.
4. **Append one line:** newlines in multi-line Bash commands are flattened to spaces, so every tool call is exactly one entry.
5. **Never fail loudly:** `exec 2>/dev/null` and `exit 0` mean the hook writes nothing to stderr and can't interrupt Claude's session.

## Checklist

- [x] `.claude/settings.json` contains a `PostToolUse` hook entry with no matcher (fires for all tools)
- [x] `.claude/hooks/log-tool-call.sh` exists, is executable (`chmod +x`, mode `100755` in git), and reads from stdin
- [x] `.claude/activity.log` contains one entry per tool call with timestamp, tool name, and relevant parameter
- [x] `settings.json` is valid JSON (`python3 -m json.tool .claude/settings.json`)
- [x] The hook runs without error: exit code `0`, no stderr output

## Testing

The included `activity.log` came from feeding the hook the `PostToolUse` JSON for a six-call session (Write → Read → Edit → Bash → Glob → TodoWrite). Each payload was run through the exact `command` string from `settings.json`. All six calls exited with `0` and wrote 0 bytes to stderr. The `python3` fallback (no `jq` on `PATH`, no `.claude/` folder yet) was tested too: it created `.claude/hooks/` and `activity.log`.

To reproduce it in a real Claude Code session:

```bash
chmod +x .claude/hooks/log-tool-call.sh
python3 -m json.tool .claude/settings.json      # validate before testing
claude                                          # start a session in this folder
# ask Claude: "Create hello.txt, read it, change 'hello' to 'hi', then run ls"
cat .claude/activity.log
```

Run `/hooks` inside Claude Code to confirm the `PostToolUse` hook is registered. On Windows, port the script to Python (`.py`) or PowerShell (`.ps1`), because `chmod` and bash don't apply there.
