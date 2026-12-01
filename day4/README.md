# Day 4 Assignments — MCP & Claude Code

| # | Assignment | Level | Solution |
|---|------------|-------|----------|
| 1 | [Configure Your First MCP Server](#assignment-1) | Easy | [`assignment1/`](assignment1/) |
| 2 | [Data Health Skill with Database MCP](#assignment-2) | Intermediate | [`assignment2/`](assignment2/) |
| 3 | [Scope a Multi-Server Setup Correctly](#assignment-3) | Intermediate | [`assignment3/`](assignment3/) |
| 4 | [Form Submission Verifier — Playwright and Database](#assignment-4) | Advanced | [`assignment4/`](assignment4/) |
| 5 | _TBD_ | _TBD_ | [`assignment5/`](assignment5/) |

---

## Assignment 1

### Configure Your First MCP Server

**Track:** MCP & Claude Code · Configuration  **Level:** Easy  **Solution:** [`assignment1/`](assignment1/)

#### Goal

Configure the Playwright MCP server in your project-level settings so the whole team automatically has browser automation available — no API keys or personal credentials required.

#### Scenario

Configure the Playwright MCP server in your project-level Claude Code settings so that Claude can open a browser, navigate pages, and interact with web applications directly from a conversation — without you copying and pasting page content.

The server package is `@playwright/mcp` and it requires no credentials — it launches a local browser process and needs only a `command` and `args` entry in your settings. Because it carries no secrets, it belongs in the project-level `.claude/settings.json` so all team members get it automatically.

#### Your Task

- `.claude/settings.json` (project-level) contains an `mcpServers` block with a `playwright` entry
- The entry's `command` is `npx` and `args` includes `@playwright/mcp`
- There is no `env` block in the entry — the server requires no credentials
- Claude can navigate to a local URL and describe the page structure when asked
- `CLAUDE.md` includes a note that the Playwright MCP server is configured at project level

#### What to Submit

Your updated `.claude/settings.json` (showing the `mcpServers` block) and an updated `CLAUDE.md` with the one-line documentation note.

#### Hints

- **Project-level vs user-level settings:** Project-level settings live at `.claude/settings.json` inside your project root. This file can be committed to the repository. Because Playwright carries no credentials, it is safe to place here so all team members get the server automatically when they open the project.
- **Why no env block is needed:** The Playwright MCP server launches a browser process on your local machine — it does not call any external API and holds no access tokens. Your entry only needs `command` and `args`. Omit the `env` field entirely.
- **Testing the connection:** After saving the settings, restart Claude Code (or reload the window in the IDE extension). Then ask Claude: "Navigate to `http://localhost:3000` and tell me the page title." Claude should open the browser and return the result without you providing any additional context.

---

## Assignment 2

### Data Health Skill with Database MCP

**Track:** MCP & Claude Code · MCP + Skills  **Level:** Intermediate  **Solution:** [`assignment2/`](assignment2/)

#### Goal

Build a combined MCP + custom skill solution that lets any team member request a data quality report with a single command — no SQL writing or manual data export required.

#### Scenario

Build a combined MCP + custom skill solution that lets any team member ask Claude for a data quality report with a single command — without writing any SQL or exporting any data manually.

The skill instructs Claude to check for three common data quality issues: rows with null values in required columns, duplicate records where uniqueness is expected, and rows where a calculated total does not match a stored value. Each issue section must include a severity label (High / Medium / Low) and a suggested corrective action.

#### Your Task

- Database MCP server is configured in user-level settings with no connection string value in the file
- Claude can list all tables in the database when asked directly (MCP verification)
- `custom-skills/data-health/SKILL.md` exists and contains skill instructions
- Invoking `/data-health` produces a formatted report with at least three issue sections
- The skill output does not require the user to paste any data — Claude queries the database via MCP
- Each issue section includes a severity label and a suggested corrective action

#### What to Submit

User-level `~/.claude/settings.json` (showing the `mcpServers` block, without credential values) and `custom-skills/data-health/SKILL.md`.

#### Hints

- **Database server configuration:** Store the connection string as an environment variable (e.g. `DB_CONNECTION_STRING`) and reference only the variable name in the `env` block — never the value itself. Export the variable in your shell profile so Claude Code can read it on startup. On Windows, the user-level settings file is at `%USERPROFILE%\.claude\settings.json`.
- **SKILL.md instruction pattern:** Name the three checks explicitly in your SKILL.md so Claude does not have to infer them: (1) find rows where a required column is null; (2) find rows where a unique column has duplicates; (3) find rows where a calculated column disagrees with a stored total column. Naming the check type produces more consistent output than leaving it open-ended.
- **Testing the combined workflow:** Test the MCP server and the skill separately. Confirm the server works by asking Claude to list all tables. Then invoke `/data-health`. If the skill runs but returns generic observations rather than real row counts, the instruction to use the database MCP tool needs to be more explicit about which tool calls to make.

---

## Assignment 3

### Scope a Multi-Server Setup Correctly

**Track:** MCP & Claude Code · Configuration Scope  **Level:** Intermediate  **Solution:** [`assignment3/`](assignment3/)

#### Goal

Produce correctly scoped settings files for a three-server MCP setup — putting shared, credential-free servers at project level and developer-specific credentials at user level.

#### Scenario

A development team of six engineers is onboarding to Claude Code with MCP. Three servers need to be set up: a database server for querying the local development database (connection string differs per developer, since each runs a local copy), a Playwright server for UI testing (needed by all developers, no credentials required), and a project-specific REST API server that connects to the team's internal deployment status API (shared base URL, individual API keys).

#### Your Task

- Database server appears only in user-level settings — connection string never in project settings
- Playwright server appears in project-level settings (shared by all developers, no credentials)
- Deployment API server: base URL in project settings as an env var name; individual API key referenced in user settings
- Neither settings file contains any literal token or secret value
- `CLAUDE.md` has an "MCP Setup" section listing the three servers, their scope, and the required environment variables

#### What to Submit

Two settings files (`~/.claude/settings.json` and `.claude/settings.json`) and the updated `CLAUDE.md` with the MCP Setup section.

#### Hints

- **Playwright needs no credentials:** The Playwright server (`@playwright/mcp` via `npx`) launches a local browser process. It needs no API keys — just `command` and `args`. This makes it safe to commit at project level with no `env` block.
- **Splitting shared vs personal config:** For the deployment API server: put the `command`, `args`, and a placeholder env entry (e.g. `DEPLOY_API_URL`) in project settings so all developers know the server exists. Put each developer's personal API key reference (e.g. `DEPLOY_API_KEY`) in user settings. Apply the same logic to the database server — only the env var name goes in project settings; the actual value lives in each developer's shell profile. On Windows, the user-level file is at `%USERPROFILE%\.claude\settings.json`.
- **What to write in CLAUDE.md:** Your CLAUDE.md section should include: a table or bullet list of each server name, whether it is user-level or project-level, and the exact environment variable names each developer must export. This becomes the onboarding checklist for new team members.

---

## Assignment 4

### Form Submission Verifier — Playwright and Database

**Track:** MCP & Claude Code · MCP + Skills Orchestration  **Level:** Advanced  **Solution:** [`assignment4/`](assignment4/)

#### Goal

Build a complete end-to-end form verification workflow that uses Playwright to submit a form and a database MCP server to confirm the record was persisted — then packages the result in a four-section verification report.

#### Scenario

Build a complete end-to-end form verification workflow using two MCP servers and one custom skill. The workflow should: accept a form URL and a unique test reference value as input; use Playwright to navigate to the form, fill in the fields using the test reference, and submit; then use the database MCP server to query whether a record containing the test reference was correctly persisted; and produce a structured verification report with four sections: Submission Steps Taken, Database Record Found, Field Validation, and Verdict.

#### Your Task

- Both Playwright and database MCP servers are configured in project-level settings with no credential values committed
- `custom-skills/verify-submission/SKILL.md` exists and explicitly instructs Claude to call both MCP servers in sequence
- The skill output includes all four sections: Submission Steps Taken, Database Record Found, Field Validation, Verdict
- The workflow can be invoked with a single command (e.g. `/verify-submission http://localhost:3000/register REF-001`) without pasting any content
- `CLAUDE.md` documents the `/verify-submission` invocation syntax and expected input format
- The workflow was successfully tested — output references actual form fields submitted and a real database record

#### What to Submit

`custom-skills/verify-submission/SKILL.md`, updated `.claude/settings.json` with both MCP servers, the updated `CLAUDE.md` entry showing the invocation syntax, and a test run output (copied into a note file) showing actual form fields submitted and a real database record found.

#### Hints

- **Testing incrementally:** Test each component before combining: ask Claude to navigate to the form URL and describe the fields it sees (Playwright only). Then ask Claude to list tables and find the record table (database only). Only then invoke `/verify-submission` to test the full orchestration. Isolation makes failures much easier to trace.
- **Defining the output sections:** In SKILL.md, define each output section explicitly: **Submission Steps Taken** — list the fields filled and values used. **Database Record Found** — the raw record returned, or "Not found". **Field Validation** — a comparison of submitted vs stored values for each field. **Verdict** — Pass (all fields match) / Fail (record missing or fields disagree) / Needs Investigation (partial match).
- **Structuring the SKILL.md steps:** Break the skill into explicit numbered steps in SKILL.md: (1) extract the URL and test reference from `$ARGUMENTS`; (2) use the Playwright MCP tool to navigate, fill the form, and submit; (3) use the database MCP tool to list tables first if the target table is not already known, then search for a row where the reference column equals the test reference; (4) compare submitted values against stored values; (5) produce the four-section output. Explicit ordering prevents Claude from skipping steps and from guessing a table name.

---

## Assignment 5

_Problem statement to be added._
