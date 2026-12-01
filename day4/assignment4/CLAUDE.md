# Project Notes

## MCP Setup

Both servers are configured at project level in `.claude/settings.json`. No credential values are committed.

| Server | Purpose | Env vars |
|--------|---------|----------|
| `playwright` | Drives a real browser to fill in and submit forms (`@playwright/mcp`) | None |
| `database` | Read-only SQL against the app database (`@modelcontextprotocol/server-postgres`) | `DB_CONNECTION_STRING`, which you export in your shell profile and never commit |

## `/verify-submission`: end-to-end form check

Submits a form in a real browser using a unique test reference, then confirms through the database MCP that the record was saved with the same values.

**Syntax**

```
/verify-submission <form-url> <test-reference>
```

**Example**

```
/verify-submission http://localhost:3000/register REF-001
```

**Input format**

| Argument | Format | Notes |
|----------|--------|-------|
| `form-url` | Full URL starting with `http://` or `https://` | The page that contains the form. The app must be running. |
| `test-reference` | 1–64 characters: letters, digits, `-` or `_`, e.g. `REF-001` | Must be **unused**. It goes into the form's reference/code field and is used to find the row. Reusing one returns *Needs Investigation* without submitting. |

**Output:** a report with four sections: **Submission Steps Taken**, **Database Record Found**, **Field Validation** and **Verdict** (PASS / FAIL / NEEDS INVESTIGATION). You never need to paste HTML or data.

**Before running:** start the app (`cd test-app && npm install && npm start`), export `DB_CONNECTION_STRING`, and check that `/mcp` shows both `playwright` and `database` as connected.
