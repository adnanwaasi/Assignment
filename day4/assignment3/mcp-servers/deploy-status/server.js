#!/usr/bin/env node
// MCP server for the team's internal deployment status API.
//
// Configuration comes only from environment variables, so no settings file ever holds a secret:
//   DEPLOY_API_URL  shared base URL, the same for the whole team (referenced in project settings)
//   DEPLOY_API_KEY  each developer's personal API key (referenced in user settings)
//
// Assumed API shape (adjust the paths to match the real API):
//   GET {DEPLOY_API_URL}/deployments?environment=<env>&limit=<n>  -> recent deployments
//   GET {DEPLOY_API_URL}/deployments/{service}                    -> latest status for one service

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const BASE_URL = process.env.DEPLOY_API_URL;
const API_KEY = process.env.DEPLOY_API_KEY;

function missingConfig() {
  const missing = [];
  if (!BASE_URL) missing.push("DEPLOY_API_URL");
  if (!API_KEY) missing.push("DEPLOY_API_KEY");
  return missing;
}

async function callApi(path) {
  const missing = missingConfig();
  if (missing.length) {
    return error(
      `Missing environment variable(s): ${missing.join(", ")}. ` +
        "Export them in your shell profile and restart Claude Code (see the MCP Setup section in CLAUDE.md)."
    );
  }
  const url = new URL(path, BASE_URL.endsWith("/") ? BASE_URL : BASE_URL + "/");
  try {
    const res = await fetch(url, {
      headers: { Authorization: `Bearer ${API_KEY}`, Accept: "application/json" },
    });
    const body = await res.text();
    if (!res.ok) {
      const hint = res.status === 401 || res.status === 403 ? " Check that DEPLOY_API_KEY is valid." : "";
      return error(`Deployment API returned ${res.status} ${res.statusText} for ${url.pathname}.${hint}`);
    }
    let text = body;
    try {
      text = JSON.stringify(JSON.parse(body), null, 2);
    } catch {
      /* not JSON: return the body as-is */
    }
    return { content: [{ type: "text", text }] };
  } catch (e) {
    return error(`Could not reach the deployment API at ${url.origin}: ${e.message}`);
  }
}

function error(message) {
  return { content: [{ type: "text", text: message }], isError: true };
}

const server = new McpServer({ name: "deploy-status", version: "1.0.0" });

server.registerTool(
  "list_deployments",
  {
    description: "List recent deployments, optionally filtered by environment (e.g. dev, staging, production).",
    inputSchema: {
      environment: z.string().optional().describe("Environment to filter by"),
      limit: z.number().int().min(1).max(100).optional().describe("Max results (default 20)"),
    },
    annotations: { readOnlyHint: true },
  },
  async ({ environment, limit }) => {
    const params = new URLSearchParams({ limit: String(limit ?? 20) });
    if (environment) params.set("environment", environment);
    return callApi(`deployments?${params}`);
  }
);

server.registerTool(
  "get_deployment_status",
  {
    description: "Get the latest deployment status for a single service.",
    inputSchema: { service: z.string().min(1).describe("Service name, e.g. checkout-api") },
    annotations: { readOnlyHint: true },
  },
  async ({ service }) => callApi(`deployments/${encodeURIComponent(service)}`)
);

await server.connect(new StdioServerTransport());
