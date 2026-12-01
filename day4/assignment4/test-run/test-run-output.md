# Test Run Output: `/verify-submission`

These are real runs on 2026-12-01 against the [`test-app`](../test-app/) registration form (`http://localhost:3000/register`), backed by PostgreSQL 16.

**How it was run:** [`run-skill-steps.mjs`](run-skill-steps.mjs) follows the SKILL.md steps in order and calls the **real MCP servers** over stdio: `@playwright/mcp` 0.0.86 in headless Chrome, and `@modelcontextprotocol/server-postgres`. The tools are the same ones Claude Code calls as `mcp__playwright__*` and `mcp__database__query`. Every value below is copied from actual tool results, and nothing was written by hand.

| Run | Command | Scenario | Verdict |
|-----|---------|----------|---------|
| 1 | `/verify-submission http://localhost:3000/register REF-001` | Normal submission | **PASS** |
| 2 | `/verify-submission http://localhost:3000/register REF-001` | Same reference reused | **NEEDS INVESTIGATION** |
| 3 | `/verify-submission http://localhost:3000/register REF-002` | Simulated bug: a DB trigger truncates `company` to 6 characters | **FAIL** |

---

## Run 1: REF-001 (PASS)

## Submission Verification Report
**Form:** http://localhost:3000/register  ·  **Test reference:** REF-001  ·  **Run at:** 2026-12-01T16:59:44.115Z

### 1. Submission Steps Taken
| # | Server | Tool | Action | Result |
|---|--------|------|--------|--------|
| 1 | database | `query` | List tables | 1 row(s) |
| 2 | database | `query` | Find reference columns | 1 row(s) |
| 3 | database | `query` | Pre-flight: is REF-001 already in registrations.reference? | 1 row(s), count = 0 |
| 4 | playwright | `browser_navigate` | Open http://localhost:3000/register | ok |
| 5 | playwright | `browser_snapshot` | Read form fields | ok |
| 6 | playwright | `browser_fill_form` | Fill 6 fields | ok |
| 7 | playwright | `browser_click` | Click "Register" | ok |
| 8 | playwright | `browser_snapshot` | Read page after submit | ok |
| 9 | playwright | `browser_close` | Close browser | ok |
| 10 | database | `query` | Look up registrations.reference = 'REF-001' | 1 row(s) |
| 11 | database | `query` | Read public.registrations column types | 8 row(s) |

**Fields submitted**
| Field (label) | Type | Snapshot ref | Value submitted |
|---------------|------|--------------|-----------------|
| Full name | textbox | e5 | `Test User REF-001` |
| Email | textbox | e7 | `ref-001@example.test` |
| Company | textbox | e9 | `Verify Co REF-001` |
| Plan | combobox | e11 | `Free` |
| Reference code | textbox | e13 | `REF-001` |
| Send me product updates | checkbox | e15 | `true` |

**Page after submit:** Heading "Registration received": "Thanks, Test User REF-001. Your reference is REF-001 (record #1)."

### 2. Database Record Found
**Table:** `public.registrations`  ·  **Matched on:** `reference = 'REF-001'`  ·  **Rows:** 1

| Column | Value |
|--------|-------|
| `id` | `1` |
| `reference` | `REF-001` |
| `full_name` | `Test User REF-001` |
| `email` | `ref-001@example.test` |
| `company` | `Verify Co REF-001` |
| `plan` | `free` |
| `newsletter` | `true` |
| `created_at` | `2026-12-01T16:59:43.489Z` |

### 3. Field Validation
| Field | Submitted | Stored (column) | Result |
|-------|-----------|-----------------|--------|
| Full name | `Test User REF-001` | `Test User REF-001` (`full_name`) | **Match** |
| Email | `ref-001@example.test` | `ref-001@example.test` (`email`) | **Match** |
| Company | `Verify Co REF-001` | `Verify Co REF-001` (`company`) | **Match** |
| Plan | `Free` | `free` (`plan`) | **Match** |
| Reference code | `REF-001` | `REF-001` (`reference`) | **Match** |
| Send me product updates | `true` | `true` (`newsletter`) | **Match** |

**Summary:** 6 of 6 fields match.

### 4. Verdict
**PASS**: Exactly one record with reference `REF-001` was found in `public.registrations`, and all 6 submitted fields match the stored values.

---

## Run 2: REF-001 again (NEEDS INVESTIGATION)

## Submission Verification Report
**Form:** http://localhost:3000/register  ·  **Test reference:** REF-001  ·  **Run at:** 2026-12-01T16:59:54.870Z

### 1. Submission Steps Taken
| # | Server | Tool | Action | Result |
|---|--------|------|--------|--------|
| 1 | database | `query` | List tables | 1 row(s) |
| 2 | database | `query` | Find reference columns | 1 row(s) |
| 3 | database | `query` | Pre-flight: is REF-001 already in registrations.reference? | 1 row(s), count = 1 |

**Form not submitted:** the pre-flight check stopped the run.

### 2. Database Record Found
Not checked after submission (pre-flight stopped the run). The pre-existing record is in `registrations.reference`.

### 3. Field Validation
Not applicable: there is no record to compare against.

### 4. Verdict
**NEEDS INVESTIGATION**: Reference `REF-001` already exists in `registrations.reference` before this test ran, so a submission could not prove anything. The form was **not** submitted. Rerun with a new, unused reference.

---

## Run 3: REF-002 with a simulated persistence bug (FAIL)

For this run only, a `BEFORE INSERT` trigger on `registrations` cut `company` down to its first 6 characters. It was dropped straight after the run.

## Submission Verification Report
**Form:** http://localhost:3000/register  ·  **Test reference:** REF-002  ·  **Run at:** 2026-12-01T17:00:06.903Z

### 1. Submission Steps Taken
| # | Server | Tool | Action | Result |
|---|--------|------|--------|--------|
| 1 | database | `query` | List tables | 1 row(s) |
| 2 | database | `query` | Find reference columns | 1 row(s) |
| 3 | database | `query` | Pre-flight: is REF-002 already in registrations.reference? | 1 row(s), count = 0 |
| 4 | playwright | `browser_navigate` | Open http://localhost:3000/register | ok |
| 5 | playwright | `browser_snapshot` | Read form fields | ok |
| 6 | playwright | `browser_fill_form` | Fill 6 fields | ok |
| 7 | playwright | `browser_click` | Click "Register" | ok |
| 8 | playwright | `browser_snapshot` | Read page after submit | ok |
| 9 | playwright | `browser_close` | Close browser | ok |
| 10 | database | `query` | Look up registrations.reference = 'REF-002' | 1 row(s) |
| 11 | database | `query` | Read public.registrations column types | 8 row(s) |

**Fields submitted**
| Field (label) | Type | Snapshot ref | Value submitted |
|---------------|------|--------------|-----------------|
| Full name | textbox | e5 | `Test User REF-002` |
| Email | textbox | e7 | `ref-002@example.test` |
| Company | textbox | e9 | `Verify Co REF-002` |
| Plan | combobox | e11 | `Free` |
| Reference code | textbox | e13 | `REF-002` |
| Send me product updates | checkbox | e15 | `true` |

**Page after submit:** Heading "Registration received": "Thanks, Test User REF-002. Your reference is REF-002 (record #2)."

### 2. Database Record Found
**Table:** `public.registrations`  ·  **Matched on:** `reference = 'REF-002'`  ·  **Rows:** 1

| Column | Value |
|--------|-------|
| `id` | `2` |
| `reference` | `REF-002` |
| `full_name` | `Test User REF-002` |
| `email` | `ref-002@example.test` |
| `company` | `Verify` |
| `plan` | `free` |
| `newsletter` | `true` |
| `created_at` | `2026-12-01T17:00:06.224Z` |

### 3. Field Validation
| Field | Submitted | Stored (column) | Result |
|-------|-----------|-----------------|--------|
| Full name | `Test User REF-002` | `Test User REF-002` (`full_name`) | **Match** |
| Email | `ref-002@example.test` | `ref-002@example.test` (`email`) | **Match** |
| Company | `Verify Co REF-002` | `Verify` (`company`) | **Mismatch** |
| Plan | `Free` | `free` (`plan`) | **Match** |
| Reference code | `REF-002` | `REF-002` (`reference`) | **Match** |
| Send me product updates | `true` | `true` (`newsletter`) | **Match** |

**Summary:** 5 of 6 fields match.

### 4. Verdict
**FAIL**: The record was saved, but 1 field(s) were stored with different values than were submitted.

---

## Appendix: Raw MCP tool calls and responses from Run 1

<details><summary>Show all tool calls</summary>

### 1. database → query
Args: `{"sql":"SELECT table_schema, table_name FROM information_schema.tables\n   WHERE table_type='BASE TABLE' AND table_schema NOT IN ('pg_catalog','information_schema') ORDER BY 1,2;"}`

~~~~
[
  {
    "table_schema": "public",
    "table_name": "registrations"
  }
]
~~~~

### 2. database → query
Args: `{"sql":"SELECT table_schema, table_name, column_name FROM information_schema.columns\n   WHERE table_schema NOT IN ('pg_catalog','information_schema')\n     AND data_type IN ('text','character varying','character')\n     AND (column_name ILIKE '%reference%' OR column_name ILIKE '%ref%' OR column_name ILIKE '%code%')\n   ORDER BY 1,2,3;"}`

~~~~
[
  {
    "table_schema": "public",
    "table_name": "registrations",
    "column_name": "reference"
  }
]
~~~~

### 3. database → query
Args: `{"sql":"SELECT COUNT(*) FROM \"public\".\"registrations\" WHERE \"reference\" = 'REF-001';"}`

~~~~
[
  {
    "count": "0"
  }
]
~~~~

### 4. playwright → browser_navigate
Args: `{"url":"http://localhost:3000/register"}`

~~~~
### Ran Playwright code
```js
await page.goto('http://localhost:3000/register');
```
### Page
- Page URL: http://localhost:3000/register
- Page Title: Register
- Console: 1 errors, 0 warnings
### Snapshot
- [Snapshot](.playwright-mcp/page-2026-12-01T16-59-43-277Z.yml)
### Events
- New console entries: .playwright-mcp/console-2026-12-01T16-59-43-193Z.log#L1
~~~~

### 5. playwright → browser_snapshot
Args: `{}`

~~~~
### Page
- Page URL: http://localhost:3000/register
- Page Title: Register
- Console: 1 errors, 0 warnings
### Snapshot
```yaml
- generic [active] [ref=e1]:
  - heading "Create an account" [level=1] [ref=e2]
  - generic [ref=e3]:
    - generic [ref=e4]: Full name
    - textbox "Full name" [ref=e5]
    - generic [ref=e6]: Email
    - textbox "Email" [ref=e7]
    - generic [ref=e8]: Company
    - textbox "Company" [ref=e9]
    - generic [ref=e10]: Plan
    - combobox "Plan" [ref=e11]:
      - option "Choose a plan" [selected]
      - option "Free"
      - option "Pro"
      - option "Team"
    - generic [ref=e12]: Reference code
    - textbox "Reference code" [ref=e13]
    - generic [ref=e14]:
      - checkbox "Send me product updates" [ref=e15]
      - text: Send me product updates
    - button "Register" [ref=e16]
```
~~~~

### 6. playwright → browser_fill_form
Args: `{"fields":[{"target":"e5","name":"Full name","type":"textbox","value":"Test User REF-001"},{"target":"e7","name":"Email","type":"textbox","value":"ref-001@example.test"},{"target":"e9","name":"Company","type":"textbox","value":"Verify Co REF-001"},{"target":"e11","name":"Plan","type":"combobox","value":"Free"},{"target":"e13","name":"Reference code","type":"textbox","value":"REF-001"},{"target":"e15","name":"Send me product updates","type":"checkbox","value":"true"}]}`

~~~~
### Ran Playwright code
```js
await page.getByRole('textbox', { name: 'Full name' }).fill('Test User REF-001');
await page.getByRole('textbox', { name: 'Email' }).fill('ref-001@example.test');
await page.getByRole('textbox', { name: 'Company' }).fill('Verify Co REF-001');
await page.getByLabel('Plan').selectOption('Free');
await page.getByRole('textbox', { name: 'Reference code' }).fill('REF-001');
await page.getByRole('checkbox', { name: 'Send me product updates' }).check();
```
~~~~

### 7. playwright → browser_click
Args: `{"element":"Register button","target":"e16"}`

~~~~
### Ran Playwright code
```js
await page.getByRole('button', { name: 'Register' }).click();
```
### Page
- Page URL: http://localhost:3000/register
- Page Title: Registered
### Snapshot
- [Snapshot](.playwright-mcp/page-2026-12-01T16-59-44-023Z.yml)
~~~~

### 8. playwright → browser_snapshot
Args: `{}`

~~~~
### Page
- Page URL: http://localhost:3000/register
- Page Title: Registered
### Snapshot
```yaml
- generic [active] [ref=f1e1]:
  - heading "Registration received" [level=1] [ref=f1e2]
  - paragraph [ref=f1e3]:
    - text: Thanks, Test User REF-001. Your reference is
    - strong [ref=f1e4]: REF-001
    - text: "(record #1)."
  - paragraph [ref=f1e5]:
    - link "Register another" [ref=f1e6] [cursor=pointer]:
      - /url: /register
```
~~~~

### 9. playwright → browser_close
Args: `{}`

~~~~
### Result
No open tabs. Navigate to a URL to create one.
### Ran Playwright code
```js
await browser.close();
```
~~~~

### 10. database → query
Args: `{"sql":"SELECT * FROM \"public\".\"registrations\" WHERE \"reference\" = 'REF-001';"}`

~~~~
[
  {
    "id": 1,
    "reference": "REF-001",
    "full_name": "Test User REF-001",
    "email": "ref-001@example.test",
    "company": "Verify Co REF-001",
    "plan": "free",
    "newsletter": true,
    "created_at": "2026-12-01T16:59:43.489Z"
  }
]
~~~~

### 11. database → query
Args: `{"sql":"SELECT column_name, data_type FROM information_schema.columns WHERE table_schema='public' AND table_name='registrations' ORDER BY ordinal_position;"}`

~~~~
[
  {
    "column_name": "id",
    "data_type": "integer"
  },
  {
    "column_name": "reference",
    "data_type": "text"
  },
  {
    "column_name": "full_name",
    "data_type": "text"
  },
  {
    "column_name": "email",
    "data_type": "text"
  },
  {
    "column_name": "company",
    "data_type": "text"
  },
  {
    "column_name": "plan",
    "data_type": "text"
  },
  {
    "column_name": "newsletter",
    "data_type": "boolean"
  },
  {
    "column_name": "created_at",
    "data_type": "timestamp with time zone"
  }
]
~~~~

</details>
