# SETUP: your personal Claude Code configuration (about 10 minutes)

Do these steps in order. The project config (`CLAUDE.md`, `.claude/settings.json`, hooks and skill) is already committed, so you only set up **your own machine**.

**Windows:** run everything below in **Git Bash** or **WSL**, because the hooks are bash scripts. Your user settings file is `%USERPROFILE%\.claude\settings.json`.

---

## 1. Check the tools (1 min)

```bash
node --version     # needs 20 or newer
claude --version   # Claude Code CLI
jq --version       # used by the hooks (they fall back to python3 if jq is missing)
git --version
```

Missing one?
- **Node:** https://nodejs.org (LTS).
- **Claude Code:** `npm install -g @anthropic-ai/claude-code`, then run `claude` once and sign in.
- **jq:** `brew install jq` (macOS), `sudo apt install jq` (Ubuntu), or `winget install jqlang.jq` (Windows).

## 2. Clone and install (2 min)

```bash
git clone <repo URL> && cd <repo>
npm ci
npx playwright install chromium   # browser for Playwright tests and the Playwright MCP server
chmod +x .claude/hooks/*.sh       # usually already set by git; harmless to repeat
```

## 3. Export your environment variables (2 min)

Add these lines to your shell profile (`~/.zshrc` on macOS, `~/.bashrc` on Linux/WSL, `~/.bash_profile` in Git Bash), fill in **your own** values, then **open a new terminal**.

```bash
export DATABASE_URL="postgresql://<user>:<password>@localhost:5432/<db_name>"
export PLAYWRIGHT_BASE_URL="http://localhost:3000"
```

| Variable | Required? | What it's for | Where the value comes from |
|----------|-----------|---------------|----------------------------|
| `DATABASE_URL` | **Yes** | Connection string for **your local** development database. The app, `npm run db:migrate`, and the `database` MCP server all use it. | Your own local Postgres: the user, password and database name you created when you installed it. Never use a shared or production URL. |
| `PLAYWRIGHT_BASE_URL` | Optional (defaults to `http://localhost:3000`) | URL of the running app for `npm run test:e2e` and the Playwright MCP server. | Change it only if your dev server runs on a different port. |

Check that both are set:
```bash
echo "$DATABASE_URL" | sed 's#//.*@#//***@#'   # prints the URL with the credentials hidden
echo "${PLAYWRIGHT_BASE_URL:-http://localhost:3000}"
```

> **Never** put real values in a committed file. `.env.example` lists the variable **names** only, and Claude is blocked from reading `.env*` files.

## 4. Add the database MCP server to your user settings (2 min)

The database server is **user-level** because every developer's database URL is different. Open `~/.claude/settings.json` (create it if it doesn't exist) and merge in this block. A copy is in [`user-settings/settings.json`](user-settings/settings.json).

```json
{
  "mcpServers": {
    "database": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres", "${DATABASE_URL}"]
    }
  }
}
```

If the file already has content, add `"database": { … }` inside the existing `"mcpServers"` object. Don't create a second `"mcpServers"` key. Then validate it:

```bash
python3 -m json.tool ~/.claude/settings.json > /dev/null && echo "valid JSON"
```

**Shortcut:** the CLI can write the same entry for you. The single quotes keep the variable name, not its value, in the file:

```bash
claude mcp add database --scope user -- npx -y @modelcontextprotocol/server-postgres '${DATABASE_URL}'
```

## 5. Verify everything (2 min)

Start Claude Code from the project root:

```bash
claude
```

1. **Trust the folder** when asked, and **approve** the `playwright` server from `.mcp.json` (asked once).
2. Run **`/mcp`**. Both `playwright` and `database` should show **connected**.
3. Run **`/hooks`**. You should see `PreToolUse` (Bash), `PostToolUse` (Write|Edit|MultiEdit) and `Stop`.
4. Run **`/permissions`**. The deny list should include `.env` and `infra/`.
5. Ask: *"List the tables in my database."* Claude should answer using the database server.
6. Run **`/changelog feat: add dark mode`**. You should get dated release notes with a **Features** section, and a desktop notification when Claude finishes.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `database` shows **failed** in `/mcp` | `DATABASE_URL` isn't set in the terminal you started `claude` from. Open a new terminal, `echo $DATABASE_URL`, and check Postgres is running. |
| `database` isn't listed at all | `~/.claude/settings.json` has a JSON error, or the block is in the wrong place. Re-run the `json.tool` check from step 4. |
| `playwright` isn't listed | You declined the `.mcp.json` prompt. Run `claude mcp reset-project-choices`, then restart `claude`. |
| Hooks don't run | Run `chmod +x .claude/hooks/*.sh`. On Windows, make sure you started `claude` from Git Bash or WSL. |
| No notification on macOS | System Settings → Notifications → allow notifications for your terminal app. |
| `/changelog` not found | The `.claude/skills/changelog` symlink didn't survive checkout (common on Windows). Run `mkdir -p .claude/skills && cp -r custom-skills/changelog .claude/skills/`. |
| Claude says a command was "Blocked by project hook" | That's intended (`rm -rf` or `DROP`). Ask a teammate if you really need it. |

Done. You don't need to ask anyone for anything else.
