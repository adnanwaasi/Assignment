# Claude Code Training Assignments

Solutions to a Claude Code training course: setting up `CLAUDE.md` files and memory, writing custom skills, configuring MCP servers, hooks and non-interactive mode, and a five-part spec-driven development case study. Most submissions are configuration and documentation (`CLAUDE.md`, `SKILL.md`, `.claude/settings.json`, `.mcp.json`, specs). Some include small runnable Node.js apps, scripts and MCP servers used to test them. Each folder has its own README with the problem statement and an explanation of the submission.

## Contents

| Folder | Topic | What's inside |
| --- | --- | --- |
| [`2711assignment1/`](2711assignment1/) | Multi-level `CLAUDE.md` setup | Personal, team-wide, `api/` and `frontend/` `CLAUDE.md` files, each rule kept at one scope |
| [`2711assignment3/`](2711assignment3/) | Memory files | A `working-style.md` memory file that keeps preferences across sessions |
| [`day3/`](day3/) | Custom skills | 1: fix flawed `SKILL.md` frontmatter. 2: `/generate-unit-tests` skill. 3: `/review-angular-code` skill with a standards reference. 4: team skill library proposal |
| [`day4/`](day4/) | MCP | 1: Playwright MCP at project level. 2: `data-health` skill with a database MCP (sample `seed.sql`). 3: multi-server scoping with a custom `deploy-status` MCP server. 4: `/verify-submission` skill using Playwright and Postgres MCP, with a test app and test runner. 5: placeholder |
| [`day5/`](day5/) | Claude Code in practice | 1: `PostToolUse` logging hook. 2: `analyse-export.sh`, which sends a CSV to `claude` in non-interactive mode. 3: full project setup (permissions, hooks, MCP, `/changelog` skill, `SETUP.md`). 4 and 5: placeholders |
| [`spec-driven-dev/`](spec-driven-dev/) | Spec-driven development | RetailFlow case study ("checkout hangs under peak load"), going from Specify through Plan, Skill and Implement to Validate. A `project-spec.md` snapshot for each day, a `checkout-health` skill, the Express app with the fix, and Playwright evidence |
| [`hotel-reservation-app.zip`](hotel-reservation-app.zip) + [`reservation-spec.md`](reservation-spec.md) | Build from a spec | Zipped React + Express + SQLite hotel reservation app built from `reservation-spec.md` (browse availability, make and cancel reservations) |

## Repository structure

```
2711assignment1/            CLAUDE.md hierarchy (root, api/, frontend/, personal/)
2711assignment3/memory/     working-style.md memory file
day3/assignment1-4/         skills: frontmatter fixes, SKILL.md files, proposal
day4/
  assignment1/              .claude/settings.json, .mcp.json (Playwright)
  assignment2/              custom-skills/data-health, sample-data/seed.sql
  assignment3/              mcp-servers/deploy-status (Node MCP server), settings split
  assignment4/              custom-skills/verify-submission, test-app/, test-run/
day5/
  assignment1/              .claude/hooks/log-tool-call.sh + activity.log
  assignment2/              scripts/analyse-export.sh, test-data.csv, analysis-report.md
  assignment3/              CLAUDE.md, SETUP.md, hooks, /changelog skill
spec-driven-dev/day1-5/     RetailFlow spec snapshots, app (day4/day5), evidence/
hotel-reservation-app.zip   zipped app; reservation-spec.md is its spec
```

## Running the code

Requires Node.js. Each project installs on its own.

**RetailFlow** (spec-driven development, final state). This is an Express store with a simulated checkout. `POST /api/admin/toggle-peak` turns on peak mode, in which checkout requests hang.

```bash
cd spec-driven-dev/day5/retailflow
npm install
npm start          # http://localhost:3000
```

**Hotel reservation app** (from the zip). The commands come from the README inside the zip.

```bash
unzip hotel-reservation-app.zip && cd hotel-reservation-app
npm run setup      # install server and client dependencies
npm start          # build the UI and start the API on http://localhost:3001
npm test           # 12 API tests (node --test)
```

**Registration test app and `/verify-submission` runner** (day 4, assignment 4). Both need a Postgres database.

```bash
export DB_CONNECTION_STRING=...      # your local Postgres
cd day4/assignment4/test-app && npm install && npm start   # http://localhost:3000/register
cd ../test-run && npm install && npm run verify
```

**Deploy-status MCP server** (day 4, assignment 3). This is a stdio MCP server built on `@modelcontextprotocol/sdk`. It is meant to be launched by Claude Code from `.mcp.json`. You can also start it directly with `node server.js` after `npm install`.

**CSV analysis script** (day 5, assignment 2). It needs the `claude` CLI on your `PATH`.

```bash
cd day5/assignment2
scripts/analyse-export.sh test-data.csv [output.md]
```

## Configuration

Some submissions read environment variables. The `.env.example` files list the names only; set the values in your shell.

- `day4/assignment3`: `DB_CONNECTION_STRING`, `DEPLOY_API_URL`, `DEPLOY_API_KEY`
- `day4/assignment4`: `DB_CONNECTION_STRING`, `PORT` (optional, default 3000)
- `day5/assignment3`: `DATABASE_URL`, `PLAYWRIGHT_BASE_URL` (optional)

## Notes

- `day4/assignment5`, `day5/assignment4` and `day5/assignment5` are placeholders ("To be added").
- The hotel reservation app is committed only as a zip archive. `reservation-spec.md` at the root is the same file as the spec inside the archive.
- Files under `personal/` and `user-settings/` show user-level config (for example `~/.claude/CLAUDE.md`) so that each submission can be reviewed in one place. They are not meant to be committed in a real project.
