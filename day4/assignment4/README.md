# Assignment 4: Form Submission Verifier (Playwright and Database)

**Track:** MCP & Claude Code · MCP + Skills Orchestration · Advanced

**Goal:** One command submits a form through Playwright, confirms through the database MCP that the record was saved, and returns a four-section verification report.

```
/verify-submission http://localhost:3000/register REF-001
```

## Submission

| Required | File |
|----------|------|
| The skill | [`custom-skills/verify-submission/SKILL.md`](custom-skills/verify-submission/SKILL.md) |
| Project settings with both MCP servers | [`.claude/settings.json`](.claude/settings.json) |
| `CLAUDE.md` entry with the invocation syntax | [`CLAUDE.md`](CLAUDE.md) |
| Test run output (note file) | [`test-run/test-run-output.md`](test-run/test-run-output.md) |

### `.claude/settings.json`

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp"]
    },
    "database": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres", "${DB_CONNECTION_STRING}"],
      "env": { "DB_CONNECTION_STRING": "${DB_CONNECTION_STRING}" }
    }
  }
}
```

Only the variable name is committed. The real connection string lives in each developer's shell profile.

## How the skill works

`SKILL.md` gives Claude numbered steps that call the two servers **in sequence**:

1. **Parse `$ARGUMENTS`:** get the form URL and the test reference, and validate them. The reference is limited to `[A-Za-z0-9_-]`, so it's safe to use in SQL.
2. **Database pre-flight** (`mcp__database__query`): list the tables, find the reference-like columns, and check that the reference **isn't already in use**. Otherwise a "pass" could just be finding an old row.
3. **Playwright** (`browser_navigate`, `browser_snapshot`, `browser_fill_form`, `browser_click`, `browser_snapshot`, `browser_close`): read the form, fill every field using fixed rules based on the reference, submit, and capture the confirmation or error.
4. **Database lookup:** `SELECT * … WHERE <reference column> = '<REF>'`, with no guessing at table names.
5. **Compare** each submitted value with its stored column (mapping and normalisation rules are in the skill).
6. **Report** in four sections: **Submission Steps Taken**, **Database Record Found** (the raw row, or *Not found*), **Field Validation** (submitted vs stored for each field) and **Verdict**:
   - **PASS:** exactly one row, all fields match.
   - **FAIL:** no row, or any field mismatches.
   - **NEEDS INVESTIGATION:** a partial match, for example unmapped fields, duplicate rows, an error page even though a row exists, or a reused reference.

## Test results

The full output is in [`test-run/test-run-output.md`](test-run/test-run-output.md). It was run against the [`test-app`](test-app/) registration form, using the real Playwright MCP (headless Chrome) and Postgres MCP servers:

| Run | Scenario | Result |
|-----|----------|--------|
| `REF-001` | Normal submission | **PASS**: 6 of 6 fields match row `public.registrations` #1 |
| `REF-001` again | Reused reference | **NEEDS INVESTIGATION**: stopped at pre-flight, nothing submitted |
| `REF-002` | Simulated bug that truncates `company` | **FAIL**: `Verify Co REF-002` was submitted but `Verify` was stored |

The runs used [`test-run/run-skill-steps.mjs`](test-run/run-skill-steps.mjs), a harness that follows the SKILL.md steps exactly and calls the same MCP tools Claude Code uses. To see it inside Claude Code itself, start the test app and run the command above.

## Supporting files

- **[`test-app/`](test-app/):** a minimal registration form (`GET`/`POST /register`) that saves to a `registrations` table. It has full name, email, company, a plan select, a reference code and a newsletter checkbox. It uses the same `DB_CONNECTION_STRING`. To run it: `cd test-app && npm install && npm start`.
- **[`.mcp.json`](.mcp.json):** a copy of the servers for Claude Code versions that load project MCP servers from `.mcp.json` (see the note in assignment 1).

## Checklist

- [x] Both MCP servers are in project-level settings, with no credential values committed
- [x] `SKILL.md` exists and explicitly tells Claude to call both MCP servers in sequence
- [x] The output has all four sections: Submission Steps Taken, Database Record Found, Field Validation, Verdict
- [x] It runs with one command, `/verify-submission <url> <REF>`, with nothing to paste
- [x] `CLAUDE.md` documents the invocation syntax and input format
- [x] It was tested, and the output shows the actual form fields submitted and a real database record
