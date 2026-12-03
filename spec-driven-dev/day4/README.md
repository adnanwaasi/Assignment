# Spec-Driven Development · Day 4

## SDD Assignment · Part 4 of 5: Configure the Tooling Layer

**Stage 3 (Implement) · Intermediate**

| Submission | File |
|------------|------|
| Project MCP config (Playwright) | [`retailflow/.mcp.json`](retailflow/.mcp.json) |
| Spec note tracing Playwright MCP to an AC, pre-fix observation, changes → AC, post-fix result | [`retailflow/project-spec.md` → Implementation (Part 4)](retailflow/project-spec.md#implementation-part-4) |
| RetailFlow app with the fix | [`retailflow/public/app.js`](retailflow/public/app.js), [`retailflow/public/style.css`](retailflow/public/style.css) |
| Raw evidence (scripts, JSON, screenshots) | [`evidence/`](evidence/) |

> `retailflow/` is now the **full RetailFlow project**: the app plus the spec, `CLAUDE.md`, `.mcp.json` and the `checkout-health` skill. The starter app (pre-fix) and the fix are **separate commits**, so `git diff` between them shows exactly what the fix changed.

### Goal

Write the MCP server configuration for your project, then give Claude Code the spec and implement the checkout fix, approving only changes that can be traced to an Acceptance Criterion.

### Scenario

The Implement stage is where the spec becomes working configuration, code, and connected tools. Every decision made here should trace back to something written in the spec: a goal it achieves, a constraint it respects, or an acceptance criterion it satisfies. An implementation choice that cannot be traced to the spec is scope that was never agreed.

In this part you configure an MCP server for your project and use it to both verify the problem and test the fix. MCP servers give an AI coding assistant access to external capabilities: browsers, file systems, databases, APIs, and more. The discipline here is the same as every other stage: a server added because it seemed useful is undocumented scope. A server added because the spec required it is a traceable implementation decision.

The right MCP tool for this assignment is **Playwright MCP**, the browser automation server covered in this module. Playwright MCP gives Claude Code a real browser: it can navigate to `localhost:3000`, click Enable Peak Load, add an item, attempt checkout, and report exactly what a user sees when the payment spinner never resolves. Configure it, use it to observe the bug firsthand, implement the fix from the spec, then re-run Playwright to confirm the acceptance criteria are met.

### Your task

- A project MCP configuration file exists in the format covered in this module with Playwright MCP (or an equivalent browser automation server) configured as a server entry
- The server entry is complete: it includes the server name, the command or connection details, and any required arguments
- `project-spec.md` contains a note naming which Acceptance Criterion required browser automation, tracing the Playwright MCP addition back to the checkout criterion from Part 1
- A pre-fix Playwright observation note records what Claude Code reported about the broken checkout: what the user sees, whether the spinner resolved, whether any error appeared
- The checkout fix is applied to the RetailFlow codebase and each changed file traces to a specific Acceptance Criterion from Part 1
- A post-fix Playwright run confirms the checkout completes within the time bound specified in the acceptance criteria

### In Claude Code

- Load your Playwright MCP config and run `/mcp` to confirm the server is connected. You should see it listed with an active status
- Ask Claude Code to test the checkout flow before the fix: *"Using Playwright, navigate to `localhost:3000`, enable peak load, add an item to the cart, and attempt checkout — tell me what the user sees"*. Note the observation
- Reference the spec in your implementation prompt: `@project-spec.md Implement the checkout timeout fix. For each file you modify, state which Acceptance Criterion it satisfies. If your approach requires changing something listed in Constraints or touching anything in Out of Scope, stop and tell me before proceeding.` Review each proposed change before approving, and reject any change that cannot be traced to the spec
- If implementation reveals that the spec was incomplete (a scenario the spec did not address, a constraint that proves impossible to honour), stop. Open `project-spec.md`, update it, and add a one-line entry to a `## Change Log` section. Code does not override the spec silently. Implementation surprises that change what the spec says are spec updates first, code changes second
- After the fix is applied, ask Claude Code to re-run the same Playwright test. The checkout should complete and the result should match the acceptance criteria written in Part 1

### What to submit

A project MCP configuration file with Playwright MCP configured, a note in `project-spec.md` tracing the Playwright MCP addition to the specific Acceptance Criterion from Part 1, a pre-fix observation note from the Playwright browser test, and the updated RetailFlow application code with the checkout timeout fix applied and a post-fix Playwright result confirming the acceptance criteria are met.

### Hints

- **Playwright MCP config:** The configuration entry for Playwright MCP uses `npx` as the command and `@playwright/mcp@latest` as the package. No API keys or environment variables are required for local use. The server launches a real browser process on your machine when Claude Code makes its first request.
- **Be specific in browser prompts:** Vague prompts produce vague observations. Instead of "test the checkout," say: "Navigate to `localhost:3000`, click the Enable Peak Load button in the yellow bar, add Trail Running Shoes to the cart, proceed to checkout, fill in the form, and click Pay Now — wait 15 seconds and tell me exactly what appears on screen." Specificity gets you evidence, not summaries.
- **The Playwright run is your acceptance test:** Whatever Claude Code reports from the post-fix Playwright run is the raw material for Part 5 validation. Keep the output: copy it into a note file. If the run shows a timeout error or an indefinite spinner, the fix did not meet the acceptance criteria. That is valuable information before you get to Part 5, not a failure.

---

## Results

### Before vs after (same browser test, peak load ON, Pay Now tapped 3 times)

| What we checked | Pre-fix | Post-fix |
|-----------------|---------|----------|
| Screen after 15 s | Spinner + "Processing payment..." forever | Amber "We couldn't confirm your payment…" at **9.55 s** |
| Elapsed time shown | No | "Processing payment... 0s → 9s", ticking every second |
| Pay Now while waiting | Enabled | **Disabled** |
| Payment requests from 3 taps | **3** | **1** |
| Cart after the attempt | Kept, but no explanation | Kept, and the message says so. Pay Now usable again |
| 375 px wide | No overflow (spinner only) | Message fits, no horizontal scroll |
| Peak OFF: time to confirmation | 590 ms | 458 ms |
| Network failure message | "Payment failed. Please try again." | Unchanged, and different from the timeout message |

![Pre-fix at 375 px, 12 s after Pay Now](evidence/pre-fix/peak-on-375px-12s.png) ![Post-fix at 375 px, 12 s after Pay Now](evidence/post-fix/peak-on-375px-12s.png)

### How each requirement was met

| Requirement | How |
|-------------|-----|
| Project MCP config | `.mcp.json` → `playwright`: `npx @playwright/mcp@latest` (the hint's exact entry) |
| Server connects | The entry was launched as written, and it answered the MCP `initialize` handshake (Playwright 1.66) and listed **25 tools**. That's the check `/mcp` performs |
| Spec note → AC | **AC1** needs browser automation: in peak mode the server never replies, so only the screen shows whether the spinner is replaced within 10 s. It also covers AC2–AC5 and AC7 |
| Pre-fix observation | Spinner forever, no error, no timer, Pay Now enabled, 3 requests from 3 taps |
| Fix traced to ACs | Only `public/app.js` (AC1–AC6) and `public/style.css` (AC1–AC3, AC7) changed. `server.js` untouched (C1), no new dependencies (C2) |
| Post-fix run | Outcome on screen at 9.55 s < 10 s (AC1), with the full run through the Playwright MCP server confirming it (34 tool calls, 0 errors) |
| Spec gaps | AC3's "how to check" assumed a server request log the app doesn't have. Updated, with a Change Log entry; the criterion text is unchanged |
| `CLAUDE.md` Tools | Filled in: `playwright` MCP and `/checkout-health` |

### How the browser tests were run

The browser tests were run by Claude in this session, not in the Claude Code CLI with the server added via `/mcp`:

- [`evidence/browser_check.py`](evidence/browser_check.py) drives real Chrome with the Playwright library. It ran the brief's exact flow before and after the fix, plus the 375 px, peak-off and network-failure checks.
- [`evidence/mcp_check.py`](evidence/mcp_check.py) starts **the `.mcp.json` server itself** and makes the same journey using only its MCP tools (`browser_navigate`, `browser_click`, `browser_type`, `browser_wait_for`, `browser_snapshot`), as Claude Code would. That ran post-fix only.

To repeat the check in Claude Code: `npm start` → `claude` → `/mcp` → paste the hint's prompt.

## Status

- [x] Starter app built (commit `c738a3b`), bug reproduced
- [x] Playwright MCP configured and connecting
- [x] Fix applied, every changed file traced to an AC
- [x] Post-fix browser run: all checks pass
- [x] Day 1 App Observations and Day 3 Test Result (pre-fix baseline) filled in from the running app
