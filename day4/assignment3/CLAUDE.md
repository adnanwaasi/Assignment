# Project Notes

## MCP Setup

This project uses three MCP servers. Shared servers with no credentials are configured at **project level** and committed. Anything personal is configured at **user level** and stays on your machine.

| Server | Purpose | Scope | Config file | Env vars you must export |
|--------|---------|-------|-------------|--------------------------|
| `playwright` | Browser automation for UI testing (`@playwright/mcp`) | Project | `.claude/settings.json` | None |
| `deploy-api` | Team deployment status API (`mcp-servers/deploy-status`) | Project (shared base URL) + User (personal key) | `.claude/settings.json` + `~/.claude/settings.json` | `DEPLOY_API_URL`, `DEPLOY_API_KEY` |
| `database` | Query your local dev database (`@modelcontextprotocol/server-postgres`) | User | `~/.claude/settings.json` | `DB_CONNECTION_STRING` |

### Onboarding checklist

1. Export the three variables in your shell profile (see `.env.example` for the names), then restart your terminal:
   ```bash
   export DB_CONNECTION_STRING="postgresql://<you>:<password>@localhost:5432/<db>"
   export DEPLOY_API_URL="<team base URL>"
   export DEPLOY_API_KEY="<your personal key>"
   ```
   On Windows, use `setx NAME "value"`. The user-level file is at `%USERPROFILE%\.claude\settings.json`.
2. Add the `database` and `deploy-api` entries to your own `~/.claude/settings.json` (template in `user-settings/settings.json`).
3. Install the deploy server's dependencies: `cd mcp-servers/deploy-status && npm install`
4. Start Claude Code in the project root and run `/mcp`. All three servers should show as connected.

### Rules

- Never put a literal token, password or connection string in any settings file. Reference the variable name only (`"${VAR}"`).
- The database server and API keys stay out of project settings, because they differ for each developer.
