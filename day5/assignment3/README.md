# Assignment 3: Design a Complete Project Setup

**Track:** Claude Code in Practice · Full Configuration · Advanced

Problem statement: see [Day 5 README](../README.md#assignment-3).

## Submission

| Required | File |
|----------|------|
| Project instructions with **MCP Setup** and **Custom Skills** sections | [`CLAUDE.md`](CLAUDE.md) |
| Permissions, Playwright MCP, PostToolUse and Stop hooks | [`.claude/settings.json`](.claude/settings.json) |
| `/changelog` skill | [`custom-skills/changelog/SKILL.md`](custom-skills/changelog/SKILL.md) |
| Personal setup guide (under 10 min) | [`SETUP.md`](SETUP.md) |

Supporting files:

| File | Why |
|------|-----|
| [`.claude/hooks/format-file.sh`](.claude/hooks/format-file.sh) | PostToolUse: runs Prettier on files Claude writes or edits |
| [`.claude/hooks/notify-done.sh`](.claude/hooks/notify-done.sh) | Stop: desktop notification (macOS, Linux or Windows) |
| [`.claude/hooks/block-dangerous-bash.sh`](.claude/hooks/block-dangerous-bash.sh) | PreToolUse: extra hook that blocks `rm -rf` and `DROP` anywhere in a command |
| [`.claude/skills/changelog`](.claude/skills/changelog) | Symlink to `custom-skills/changelog`, so `/changelog` loads for everyone |
| [`.mcp.json`](.mcp.json) | Same Playwright entry, because current Claude Code reads project MCP servers from here (see the day4 note) |
| [`.env.example`](.env.example) | Variable **names** only |
| [`user-settings/settings.json`](user-settings/settings.json) | Template for the user-level `database` MCP server |
| [`test-run/`](test-run/) | Sample commits and the `/changelog` output for them |

## The six capability layers

| # | Layer | Where | What it does for this team |
|---|-------|-------|----------------------------|
| 1 | **CLAUDE.md** | `CLAUDE.md` | Exact commands, folder layout, code rules, a fixed code-review format, plus the MCP Setup and Custom Skills sections. No aspirational lines like "write clean code". |
| 2 | **Permissions** | `.claude/settings.json` → `permissions` | **Deny:** `.env*`, keys and secrets, writes to `infra/`, `deploy/`, `.github/workflows/`, edits to existing migrations, edits to the Claude config itself, plus `rm -rf`, `sudo`, force-push, `git clean`, `psql`, `curl` and `wget`. **Ask:** installs, migrations, commit, push, checkout, reset. **Allow:** tests, lint, typecheck, read-only git, Playwright MCP. |
| 3 | **Sessions / context** | `CLAUDE.md` + `SETUP.md` | CLAUDE.md loads into every session, so juniors get the same rules automatically. Project config is shared and committed, while personal config (database URL, user-level MCP) stays in `~/.claude/` and the shell profile. |
| 4 | **Custom skill** | `custom-skills/changelog/SKILL.md` | `/changelog` reads commits from `$ARGUMENTS`, pasted or piped text, or `git log` since the last tag. It groups them into Features, Fixes and Chores (plus Breaking Changes), writes one plain-English sentence per commit, and outputs Markdown with a dated header. |
| 5 | **MCP server** | `.claude/settings.json` + `.mcp.json` (Playwright), `~/.claude/settings.json` (database) | Playwright is project-level because it has no credentials. The database server is user-level because each developer has their own `DATABASE_URL`. |
| 6 | **Hooks** | `.claude/settings.json` → `hooks` | **PostToolUse** formats, **Stop** notifies, and an extra **PreToolUse** blocks destructive commands. |

## Junior-developer safety

Following the hint, the **denylist does the heavy lifting**. Two things make it sturdier:

- **Deny rules match the start of a command,** so `cd src && rm -rf ../dist` or `psql -c 'DROP TABLE users'` could slip past `Bash(rm -rf:*)`. The PreToolUse hook checks the **whole** command line and blocks it with exit code `2`.
- **Claude can't loosen its own guardrails.** `.claude/settings.json` and `.claude/hooks/**` are on the deny list for Edit and Write.

## Checklist

- [x] `CLAUDE.md` contains only specific, actionable instructions, including the MCP Setup and Custom Skills sections
- [x] Project `settings.json` is valid JSON with permissions, Playwright MCP, a PostToolUse hook and a Stop hook
- [x] No credential values in any committed file, only variable names (`${DATABASE_URL}`)
- [x] `custom-skills/changelog/SKILL.md` has clear instructions for generating release notes
- [x] `SETUP.md` lists every environment variable (`DATABASE_URL`, `PLAYWRIGHT_BASE_URL`) and what each is for
- [x] `SETUP.md` is self-contained: prerequisites, five timed steps, a verification list and a troubleshooting table

## Testing

| What | Result |
|------|--------|
| `python3 -m json.tool` on all three JSON files | Valid |
| `bash -n` on all three hooks | No syntax errors |
| PreToolUse with 8 destructive commands (`rm -rf x`, `cd src && rm -rf ../dist`, `rm -fr`, `rm -r -f`, `rm --recursive --force`, `sudo rm -Rf /`, `psql … 'DROP TABLE users'`, `echo 'drop database app' \| psql`) | All blocked, exit `2` with a message |
| PreToolUse with 6 safe commands (`npm test`, `rm file.txt`, `rm -r olddir`, `git log`, `grep -r 'dropdown'`, `npm run format`) | All allowed, exit `0` |
| PostToolUse on a `.ts` file, a non-matching file, a missing file, and with no Prettier installed | Prettier called only for the `.ts` file; every case exits `0` with empty stderr |
| Stop hook | Exit `0`, empty stderr |

**`/changelog`:** [`test-run/sample-commits.txt`](test-run/sample-commits.txt) has 10 commits, including a merge commit, a breaking change (`!`) and one with no prefix. [`test-run/changelog-output.md`](test-run/changelog-output.md) shows the result of following the skill on them. The merge is dropped, the breaking change is listed at the top and under Fixes, and the unprefixed "handle crash…" lands in Fixes. Claude Code couldn't sign in where this was built, so that output was written by following `SKILL.md` step by step, not by a live `/changelog` run. To check it yourself:

```bash
claude -p "/changelog $(cat test-run/sample-commits.txt)"
```
