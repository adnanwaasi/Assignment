# Assignment 3: Scope a Multi-Server Setup Correctly

**Track:** MCP & Claude Code · Configuration Scope · Intermediate

**Goal:** Write correctly scoped settings files for a three-server MCP setup. Shared servers with no credentials go at project level, and each developer's own credentials go at user level.

## Scoping decisions

| Server | What's shared | What's personal | Where it goes |
|--------|---------------|-----------------|---------------|
| **Playwright** | Everything: `command` and `args` | Nothing, since it needs no credentials | **Project:** `.claude/settings.json` |
| **Deployment API** | The server definition and the base URL variable name `DEPLOY_API_URL` | Each engineer's `DEPLOY_API_KEY` | **Split:** project holds the server and URL reference, user holds the key reference |
| **Database** | Nothing, because each engineer runs a local copy | The connection string `DB_CONNECTION_STRING` | **User:** `~/.claude/settings.json` |

## Submission

### Project level: [`.claude/settings.json`](.claude/settings.json) (committed)

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp"]
    },
    "deploy-api": {
      "command": "node",
      "args": ["mcp-servers/deploy-status/server.js"],
      "env": {
        "DEPLOY_API_URL": "${DEPLOY_API_URL}"
      }
    }
  }
}
```

### User level: [`~/.claude/settings.json`](user-settings/settings.json) (not committed; template copy here)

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
    },
    "deploy-api": {
      "env": {
        "DEPLOY_API_KEY": "${DEPLOY_API_KEY}"
      }
    }
  }
}
```

### [`CLAUDE.md`](CLAUDE.md): the "MCP Setup" section

This lists all three servers, their scope, their config file and the exact environment variables to export, followed by an onboarding checklist for new engineers.

## Checklist

- [x] Database server is only in user-level settings, and the connection string never appears in project settings
- [x] Playwright server is in project-level settings, shared by everyone, with no credentials and no `env` block
- [x] Deployment API: the base URL is in project settings as a variable name, and each personal API key is referenced in user settings
- [x] Neither settings file contains a literal token or secret value; every `env` value is a `${VAR}` reference (checked by script)
- [x] `CLAUDE.md` has an "MCP Setup" section listing the servers, their scopes and the required environment variables

## Extras

- **[`mcp-servers/deploy-status/`](mcp-servers/deploy-status/server.js):** a working, project-specific MCP server for the deployment API, so the `deploy-api` entry points at real code. It reads `DEPLOY_API_URL` and `DEPLOY_API_KEY` only from the environment and exposes two read-only tools, `list_deployments` and `get_deployment_status`. I tested it against a mock API: it lists its tools, makes authorised calls, reports a bad key as 401, and names any missing variables. The endpoint paths are assumptions, so adjust them to match the real API. Run `npm install` in that folder once.
- **[`.env.example`](.env.example):** the three variable names, with no values.
- **[`.mcp.json`](.mcp.json):** a copy of the project-level servers. As far as I know, current Claude Code loads project-scoped MCP servers from `.mcp.json`, and user-scoped ones from `~/.claude.json` (`claude mcp add --scope user`), rather than from the `mcpServers` key in `settings.json`.

## How the split works for `deploy-api`

An MCP server process inherits the environment of the shell that launched Claude Code. Because of that, `DEPLOY_API_KEY` reaches the server as long as it's exported, and the user-level entry only *documents and references* it, without ever storing its value. If your Claude Code version doesn't merge the two `deploy-api` entries, the server still works, because the key comes from your shell either way.
