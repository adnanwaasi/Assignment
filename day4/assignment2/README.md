# Assignment 2: Data Health Skill with Database MCP

**Track:** MCP & Claude Code · MCP + Skills · Intermediate

**Goal:** Let any team member get a data quality report with one command, `/data-health`, without writing SQL or exporting data.

## Contents

| File | What it is |
|------|------------|
| [`user-settings/settings.json`](user-settings/settings.json) | Copy of the user-level `~/.claude/settings.json` `mcpServers` block, with no credential values |
| [`custom-skills/data-health/SKILL.md`](custom-skills/data-health/SKILL.md) | The skill: schema discovery, the three named checks, a severity rubric and the report template |
| [`sample-data/seed.sql`](sample-data/seed.sql) | Small Postgres shop database with each issue type planted, for testing |
| [`sample-data/sample-report.md`](sample-data/sample-report.md) | What `/data-health` produces against the seed data |

## 1. User-level MCP config: `~/.claude/settings.json`

On Windows this file is at `%USERPROFILE%\.claude\settings.json`.

```json
{
  "mcpServers": {
    "database": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres", "${DB_CONNECTION_STRING}"],
      "env": {
        "DB_CONNECTION_STRING": "${DB_CONNECTION_STRING}"
      }
    }
  }
}
```

The file references only the **variable name**. Claude Code expands `${DB_CONNECTION_STRING}` from your shell when it starts, so the real connection string never appears in the file. It goes in your shell profile instead:

```bash
# ~/.bashrc or ~/.zshrc
export DB_CONNECTION_STRING="postgresql://user:password@localhost:5432/shop_demo"
```

```powershell
# Windows (PowerShell)
setx DB_CONNECTION_STRING "postgresql://user:password@localhost:5432/shop_demo"
```

The server is user-level rather than project-level because a connection string is a personal credential and differs for each developer, so it must never be committed. Contrast this with the Playwright server in assignment 1, which needed no credentials.

> **Note:** As far as I know, current Claude Code reads user-scoped MCP servers from `~/.claude.json`, which `claude mcp add --scope user` writes. If the server doesn't show up in `/mcp`, register the same entry with:
> ```bash
> claude mcp add database --scope user -- npx -y @modelcontextprotocol/server-postgres '${DB_CONNECTION_STRING}'
> ```
> The single quotes keep the variable unexpanded, so only its name is saved.

## 2. The skill: `custom-skills/data-health/SKILL.md`

The skill names the three checks explicitly, so Claude doesn't have to infer them:

1. **Null values in required columns.** Nullable foreign keys, emails, business keys, money fields and status.
2. **Duplicate records where uniqueness is expected.** Business keys with no `UNIQUE` constraint: email, order number, SKU and similar.
3. **Calculated totals that don't match stored values.** `quantity × unit_price` against `line_total`, `subtotal + tax` against `total`, and the sum of child line totals against the parent subtotal.

It also tells Claude exactly which tool to call (`mcp__database__query`) and gives the SQL for each step. That way Claude returns real row counts instead of generic observations. Every finding gets a **High / Medium / Low** severity from a fixed rubric and a **suggested corrective action**. The skill is read-only, so it recommends fixes but never runs them.

To install it, Claude Code loads skills from `~/.claude/skills/` (personal) or `.claude/skills/` (project):

```bash
mkdir -p ~/.claude/skills
cp -r custom-skills/data-health ~/.claude/skills/
```

## 3. Testing

1. **Load the sample data (optional):** `createdb shop_demo && psql "$DB_CONNECTION_STRING" -f sample-data/seed.sql`
2. **Check the MCP server:** start Claude Code, run `/mcp` and confirm that `database` is connected. Then ask *"List all tables in the database."* You should get `customers`, `order_items`, `orders` and `products`.
3. **Run the skill:** `/data-health`. You can also limit it to certain tables, for example `/data-health orders order_items`.
4. **Compare** the result with [`sample-report.md`](sample-data/sample-report.md): 3 report sections, each with a severity and a corrective action, and no data pasted by you.

## Checklist

- [x] Database MCP server is in the user-level settings, with no connection string value in the file
- [x] `custom-skills/data-health/SKILL.md` exists and contains the skill instructions
- [x] `/data-health` produces a formatted report with at least three issue sections
- [x] Claude queries the database through MCP, so the user pastes nothing
- [x] Each issue section has a severity label and a suggested corrective action
- [ ] Claude lists all tables when asked. This has to be confirmed on your machine (step 2 above).
