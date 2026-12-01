# Assignment 1: Configure Your First MCP Server

**Track:** MCP & Claude Code · Configuration · Easy

**Goal:** Configure the Playwright MCP server in project-level settings, so the whole team gets browser automation with no API keys or personal credentials.

## Submission

### `.claude/settings.json`

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp"]
    }
  }
}
```

### `CLAUDE.md` note

> **Playwright MCP server** is configured at project level in `.claude/settings.json`, so it's shared with the whole team. It needs no credentials.

## Checklist

- [x] `.claude/settings.json` (project-level) has an `mcpServers` block with a `playwright` entry
- [x] `command` is `npx`, and `args` includes `@playwright/mcp`
- [x] No `env` block, because the server launches a local browser and holds no secrets
- [x] `CLAUDE.md` notes that Playwright MCP is configured at project level
- [ ] Claude can navigate to a local URL and describe the page (see *Testing* below)

## Why project-level, and why no `env`

- **Project-level:** `.claude/settings.json` lives in the project root and is committed to the repo, so everyone who opens the project gets the server automatically. That's only safe because the entry holds no secrets.
- **No `env`:** `@playwright/mcp` runs a browser on the local machine. It calls no external API and needs no tokens, so `command` and `args` are all it needs.
- **`-y`:** This lets `npx` install the package without asking for confirmation, so the server starts without a prompt.

## Testing

1. Start any local app, for example `npx serve -l 3000`.
2. Restart Claude Code from this folder, or reload the IDE window.
3. Run `/mcp` and confirm that `playwright` shows as connected.
4. Ask: *"Navigate to http://localhost:3000 and tell me the page title."* Claude should open the browser and answer without you pasting any page content.

## Note: `.mcp.json`

Current Claude Code releases read project-scoped MCP servers from **`.mcp.json`** in the project root, which is what `claude mcp add --scope project` writes. This folder includes an identical `.mcp.json` as well, so the server actually loads, while `.claude/settings.json` stays the submission the assignment asks for. Claude Code asks once for approval before using a project-scoped server from `.mcp.json`.
