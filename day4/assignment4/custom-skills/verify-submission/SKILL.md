---
name: verify-submission
description: End-to-end form submission check. Uses the Playwright MCP server to fill in and submit a web form with a unique test reference, then the database MCP server to confirm the record was saved, and reports Submission Steps Taken, Database Record Found, Field Validation and Verdict. Use when the user runs /verify-submission <form-url> <test-reference>.
argument-hint: "<form-url> <test-reference>   e.g. http://localhost:3000/register REF-001"
allowed-tools: mcp__playwright__browser_navigate, mcp__playwright__browser_snapshot, mcp__playwright__browser_fill_form, mcp__playwright__browser_select_option, mcp__playwright__browser_click, mcp__playwright__browser_wait_for, mcp__playwright__browser_close, mcp__database__query
---

# Verify Form Submission

Submit a form in a real browser, then prove from the database that what was typed is what was stored. Use **two MCP servers, in this order**:

1. **Playwright** (`mcp__playwright__*`) to open, fill in and submit the form.
2. **Database** (`mcp__database__query`, one `sql` argument, read-only) to find and read the saved record.

Never ask the user to paste HTML, screenshots or database rows. Get everything through these tools. Every value in the report must come from a tool result in this run.

Follow the steps **in order**. Don't skip a step and don't guess a table or column name.

---

## Step 1: Parse `$ARGUMENTS`

`$ARGUMENTS` is `<form-url> <test-reference>`.

- `FORM_URL` is the first token. It must start with `http://` or `https://`.
- `REF` is the second token. It must match `^[A-Za-z0-9_-]{1,64}$`.

If either one is missing or invalid, stop and reply:
`Usage: /verify-submission <form-url> <test-reference>   e.g. /verify-submission http://localhost:3000/register REF-001`

Because `REF` contains only letters, digits, `-` and `_`, it's safe to use inside a SQL string literal in later steps.

## Step 2: Pre-flight database check (database MCP)

Make sure the database is reachable, and that `REF` isn't already in it. If it were, a pass would prove nothing.

1. List the tables:
   ```sql
   SELECT table_schema, table_name FROM information_schema.tables
   WHERE table_type = 'BASE TABLE' AND table_schema NOT IN ('pg_catalog','information_schema')
   ORDER BY 1, 2;
   ```
2. Find candidate **reference columns**: text columns whose name contains `reference`, `ref` or `code`.
   ```sql
   SELECT table_schema, table_name, column_name FROM information_schema.columns
   WHERE table_schema NOT IN ('pg_catalog','information_schema')
     AND data_type IN ('text','character varying','character')
     AND (column_name ILIKE '%reference%' OR column_name ILIKE '%ref%' OR column_name ILIKE '%code%')
   ORDER BY 1, 2, 3;
   ```
3. For each candidate, run `SELECT COUNT(*) FROM <schema>.<table> WHERE <column> = '<REF>';`

If any count is above 0, **stop**. Report `Verdict: Needs Investigation`, explaining that reference `REF` already exists in `<table>.<column>` and the user should rerun with a new reference.
If the `mcp__database__query` tool is unavailable or errors, stop and tell the user to check `/mcp` and that `DB_CONNECTION_STRING` is exported.

## Step 3: Fill in and submit the form (Playwright MCP)

1. `mcp__playwright__browser_navigate` with `url = FORM_URL`.
2. `mcp__playwright__browser_snapshot` to read the form. Note every input, select, checkbox and textarea: its label, its `ref` from the snapshot, its type, and whether it's required. Also note the submit button's `ref`.
3. Choose a value for **every** field using these rules, and record each one:

   | Field (by label or name) | Value to use |
   |--------------------------|--------------|
   | Reference / ref / code | `REF` exactly |
   | Name / full name | `Test User REF` |
   | Email | `<ref>@example.test`, where `<ref>` is `REF` in lowercase |
   | Company / organisation | `Verify Co REF` |
   | Phone | `+15550100` |
   | Select / combobox | The first option that isn't a placeholder (record its visible text) |
   | Checkbox | `true` |
   | Any other text or textarea | `REF` |

4. `mcp__playwright__browser_fill_form` with all the fields in one call, as `{target, name, type, value}` objects using the `ref`s from the snapshot. If a select doesn't take its value, use `mcp__playwright__browser_select_option` for it.
5. `mcp__playwright__browser_click` on the submit button.
6. `mcp__playwright__browser_snapshot` to read the result page. Record the page title or heading, any confirmation text, and any validation error.
   - If the page shows an error or stays on the form with errors, record that. Still carry on to Step 4, because the record may or may not have been written.
7. `mcp__playwright__browser_close`.

## Step 4: Find the saved record (database MCP)

1. For each reference column from Step 2, run:
   `SELECT * FROM <schema>.<table> WHERE <column> = '<REF>';`
2. If no reference column exists, or none of them returns a row, search the text columns of each table that has a column matching any submitted field name (for example `email`):
   `SELECT * FROM <schema>.<table> WHERE email = '<ref>@example.test';`
3. Keep the **exact rows returned**. 0 rows means "Not found". More than 1 row means a duplicate, which you should flag.

## Step 5: Compare submitted values with stored values

For each field you submitted, find the stored column in the row from Step 4. Try these in order, and use each column at most once:

1. **The reference field** maps to the column the record was found by in Step 4.
2. **The label in snake_case** equals a column name, for example "Full name" → `full_name`.
3. **A word in the label** equals a column name, for example "Email address" → `email`.
4. **A checkbox** maps to the only unused `boolean` column, if there is exactly one.
5. Ignore system columns (`id`, `created_at`, `updated_at`). They aren't submitted fields.

Then compare:

1. Normalise before comparing: trim whitespace; compare selects case-insensitively (the visible text `Pro` matches a stored `pro`); treat checkbox `true` as a stored `true`, `t`, `1` or `yes`; treat an empty optional field as a stored `NULL`.
2. Give each field one result: **Match**, **Mismatch** (both values exist and differ), or **Not stored** (no matching column was found).

## Step 6: Write the report

Use exactly these four sections, in this order:

```markdown
# Submission Verification Report
**Form:** <FORM_URL>  ·  **Test reference:** <REF>  ·  **Run at:** <timestamp>

## 1. Submission Steps Taken
| # | Tool | Action | Result |
|---|------|--------|--------|
(one row per MCP tool call in Steps 2–4, in order)

**Fields submitted**
| Field (label) | Type | Snapshot ref | Value submitted |
|---------------|------|--------------|-----------------|

**Page after submit:** <heading / confirmation text, or the error shown>

## 2. Database Record Found
**Table:** <schema.table>  ·  **Matched on:** <column> = '<REF>'  ·  **Rows:** <n>
(the raw row as a table of column → value, or **Not found**)

## 3. Field Validation
| Field | Submitted | Stored (column) | Result |
|-------|-----------|-----------------|--------|
(**Match** / **Mismatch** / **Not stored** for every submitted field)
**Summary:** <x> of <y> fields match.

## 4. Verdict
**PASS** | **FAIL** | **NEEDS INVESTIGATION**
<one or two sentences explaining why, plus a next step if it isn't a pass>
```

### Verdict rules

- **PASS:** exactly one record was found, and every submitted field is a **Match**.
- **FAIL:** no record was found, or any field is a **Mismatch**.
- **NEEDS INVESTIGATION:** a partial match. The record was found and there are no mismatches, but one or more fields are **Not stored**; or more than one row matched; or the page showed an error even though a row exists; or the reference already existed before the test (Step 2).
