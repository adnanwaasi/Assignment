# Day 5 Assignments — Claude Code in Practice

| # | Assignment | Level | Solution |
|---|------------|-------|----------|
| 1 | [Write a Logging Hook](#assignment-1) | Easy | [`assignment1/`](assignment1/) |
| 2 | [Analyse a Database Export](#assignment-2) | Intermediate | [`assignment2/`](assignment2/) |
| 3 | [Design a Complete Project Setup](#assignment-3) | Advanced | [`assignment3/`](assignment3/) |
| 4 | _TBD_ | _TBD_ | [`assignment4/`](assignment4/) |
| 5 | _TBD_ | _TBD_ | [`assignment5/`](assignment5/) |

---

## Assignment 1

### Write a Logging Hook

**Track:** Claude Code in Practice · Hooks  **Level:** Easy  **Solution:** [`assignment1/`](assignment1/)

#### Goal

Configure a `PostToolUse` hook and write a shell script that logs every Claude Code tool call to `.claude/activity.log` with timestamp, tool name, and relevant parameter.

#### Scenario

Configure a `PostToolUse` hook in your project-level `.claude/settings.json` that logs every tool call Claude makes to a file named `.claude/activity.log`. Each log entry should record the timestamp, the tool name, and the path of the file affected (for file-writing tools) or the command executed (for Bash tool calls).

Write a small shell script at `.claude/hooks/log-tool-call.sh` that reads the tool context from stdin, extracts the relevant fields using `jq` or shell tools, and appends a formatted log entry to `.claude/activity.log`. The log file and the `hooks/` directory should both be created by the script if they do not exist.

#### Your Task

- `.claude/settings.json` contains a `PostToolUse` hook entry with no matcher (fires for all tools)
- `.claude/hooks/log-tool-call.sh` exists, is executable, and reads from stdin
- `.claude/activity.log` contains one entry per tool call with timestamp, tool name, and relevant parameter
- The `settings.json` is valid JSON — no syntax errors
- The hook runs without error — no error output in stderr when a tool call fires

#### What to Submit

Two files: `.claude/settings.json` with the `PostToolUse` hook configured, and `.claude/hooks/log-tool-call.sh` — plus an `.claude/activity.log` showing at least four entries from a test session.

#### Hints

- **Making the script executable:** Run `chmod +x .claude/hooks/log-tool-call.sh` after creating the file. The hook command in settings.json should be the absolute or relative path to the script, e.g. `".claude/hooks/log-tool-call.sh"`. Claude Code executes it via the system shell. On Windows, use a Python (`.py`) or PowerShell (`.ps1`) script instead — `chmod` does not apply.
- **Validating settings.json:** Run `python3 -m json.tool .claude/settings.json` after editing to confirm the JSON is valid. A single syntax error (trailing comma, unclosed brace) silently disables all hooks. Validate before testing.
- **Reading stdin in the hook script:** The hook receives JSON on stdin. Read it into a variable: `INPUT=$(cat)`. Then extract fields: `TOOL=$(echo "$INPUT" | jq -r '.tool_name')`. If jq is not available, use Python: `python3 -c "import json,sys; d=json.load(sys.stdin); print(d['tool_name'])"`.

---

## Assignment 2

### Analyse a Database Export

**Track:** Claude Code in Practice · Non-Interactive Mode  **Level:** Intermediate  **Solution:** [`assignment2/`](assignment2/)

#### Goal

Write a shell script that passes a CSV export to Claude Code in non-interactive mode, analyses it for data quality issues, and writes the results to `analysis-report.md`.

#### Scenario

Write a shell script at `scripts/analyse-export.sh` that takes a CSV file exported from the local development database as its argument, passes it to Claude Code in non-interactive mode with a data quality analysis prompt, and writes the analysis to a file named `analysis-report.md`. The script should exit with a non-zero code if the Claude invocation fails.

The analysis prompt should ask Claude to: identify rows with suspicious values (nulls in required fields, values outside expected ranges, duplicate IDs); write a one-paragraph summary of the overall data quality; and list up to five specific anomalies with row references. The prompt must instruct Claude to output in Markdown with three clearly labelled sections. Use `--max-turns 1` and `--output-format text`.

#### Your Task

- `scripts/analyse-export.sh` exists, is executable, and accepts a CSV file path as its argument
- Claude is invoked with `--print`, `--max-turns 1`, and `--output-format text`
- `analysis-report.md` is created containing all three sections after a successful run
- The report correctly identifies at least the deliberate anomalies in the synthetic CSV
- Script exits 0 on success and non-zero on Claude invocation failure, with a diagnostic on stderr

#### What to Submit

Two files: `scripts/analyse-export.sh` (executable) and a sample `test-data.csv` with deliberate anomalies — plus the `analysis-report.md` generated from running the script against that CSV.

#### Hints

- **Building a useful synthetic CSV:** A simple CSV with columns `id,name,email,age,score` works well. Add deliberate problems: one row with a blank `email`, one row where `id` is duplicated, and one row where `age` is `-5`. These are distinct enough that Claude's output should reference each one specifically, making the report easy to verify.
- **Checking the exit code:** After the Claude invocation, check `$?`: `if [ $? -ne 0 ]; then echo "Claude invocation failed" >&2; exit 1; fi`. Or use `set -e` at the top of the script so any non-zero exit automatically propagates without needing explicit checks.
- **Piping the CSV into Claude:** Use: `cat "$1" | claude -p "Analyse this CSV for data quality issues ..." --max-turns 1 --output-format text > analysis-report.md`. The piped CSV becomes Claude's context; the `-p` argument is the instruction. Check that `$1` is provided and the file exists before passing it.

---

## Assignment 3

### Design a Complete Project Setup

**Track:** Claude Code in Practice · Full Configuration  **Level:** Advanced  **Solution:** [`assignment3/`](assignment3/)

#### Goal

Design and implement a complete Claude Code configuration for a five-person development team, covering all six capability layers: CLAUDE.md, permissions, sessions/context, a custom skill, an MCP server, and at least two hooks.

#### Scenario

Design and implement a complete Claude Code configuration for a five-person development team working on a web application. The setup must cover all six capability layers: CLAUDE.md, permissions, sessions/context, a custom skill, an MCP server, and at least two hooks.

The team context: they write TypeScript, use a local database for development, run Playwright for browser testing, and want Claude to help with code reviews and changelog generation. The project must be safe enough for a junior developer to use Claude Code without risking accidental damage to sensitive files.

Deliverables: (1) a `CLAUDE.md` at the project root that is concise, specific, and includes an MCP Setup section and a Custom Skills section; (2) a `.claude/settings.json` with permissions, the Playwright MCP server, and at least two hooks (one PostToolUse for formatting, one Stop for a completion notification); (3) a `custom-skills/changelog/SKILL.md` for a `/changelog` skill that generates release notes from a list of commit messages; (4) a `SETUP.md` document that a new developer can follow to complete their personal user-level configuration in under ten minutes.

#### Your Task

- `CLAUDE.md` contains only specific, actionable instructions — no aspirational guidelines
- Project `settings.json` is valid JSON with permissions, Playwright MCP, PostToolUse hook, and Stop hook
- No credential values appear in any committed file — only environment variable names
- `custom-skills/changelog/SKILL.md` exists with clear instructions for generating release notes
- `SETUP.md` lists every environment variable the developer must export and explains what each is for
- A new developer following `SETUP.md` can complete personal configuration without asking the team for help

#### What to Submit

Four files: `CLAUDE.md` (project root), `.claude/settings.json`, `custom-skills/changelog/SKILL.md`, and `SETUP.md`.

#### Hints

- **Order the layers — then test SETUP.md:** Write CLAUDE.md first — it informs everything else. Then set permissions based on what Claude actually needs to do. Then add the MCP server. Then write the skill. Then add hooks last, after the baseline behaviour is working. Each layer should feel necessary given what came before it. The best test of SETUP.md is to follow it yourself from a clean state — if you hit a step that raises a question not covered, add the answer before submitting.
- **Junior developer safety:** For a setup safe enough for a junior developer, the permission denylist is more important than the allowlist. Deny: write access to any infrastructure or deployment directory, access to `.env` files, and any Bash command that contains `rm -rf` or `DROP`. Being explicit about what is off-limits is clearer and more robust than trying to enumerate everything that is allowed.
- **Writing a useful /changelog skill:** The SKILL.md for `/changelog` should tell Claude: (1) to read commit messages from the `$ARGUMENTS` or from stdin; (2) group them into categories (Features, Fixes, Chores); (3) write one sentence per commit in plain English; (4) output as Markdown with a dated header. Test it with a sample set of commit messages before declaring it done.
