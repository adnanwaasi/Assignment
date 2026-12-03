# RetailFlow: Claude Code instructions

Source of truth: [`project-spec.md`](project-spec.md) (US-01, checkout reliability during peak sale events). Read it before changing code. Only make changes that trace to an Acceptance Criterion (AC1–AC9), and name the AC in your summary.

## Boundaries

Do **not** work on any of these, even if asked in passing. They are out of scope for this phase (copied from the spec's Out of Scope section):

| ID | Deferred item | Why it was set aside |
|----|---------------|----------------------|
| **O1** | Scaling checkout infrastructure to handle peak traffic (more servers, load balancing, caching) | Needs capacity planning by the platform team. This phase fixes what the shopper experiences when checkout is slow, not the slowness itself. |
| **O2** | Automated alerting and dashboards that flag checkout degradation to ops in real time | Separate observability project, planned once the shopper-facing fix is live. |
| **O3** | Automatically refunding or voiding duplicate charges that have already happened | Historical clean-up is an ops/finance process. This phase stops new duplicates. |
| **O4** | Degraded-mode fallback (queueing orders for later, switching to a backup payment provider) | Needs new backend and provider agreements. Phase 1 gives the shopper a clear outcome instead. |
| **O5** | Retailer portal issues for Priya (live stock data) and Marcus (bulk pricing validation) | Different user stories with different users, specced separately. |
| **O6** | Redesigning the checkout page layout or visual style | US-01 is about reliability and feedback, not appearance. A redesign would widen the scope and the testing load. |

If a request touches one of these, stop and say which boundary it hits.

_Verified in Part 5 (2026-12-03): all six were respected by the Part 4 fix, and none has been relaxed._

## Conventions

Derived from the spec's Constraints (C1–C7):

1. **Don't change the server's payment behaviour** (C1). `POST /api/checkout` stands in for a third-party processor that may never respond. Handle it on the client: don't add server-side timeouts or make it respond faster.
2. **No new dependencies** (C2). Use only Express on the server and plain HTML/CSS/JavaScript in `public/`. Don't add npm packages, frameworks, bundlers or CDN scripts.
3. **Never store or log card data** (C3). Card number, expiry and CVV must not go into `localStorage`, `sessionStorage`, cookies, `console.log` or server logs. Only the cart may be saved in `localStorage` (`rf-cart`).
4. **Mobile first at 375 px** (C4). Any new UI state (pending, confirmed, not confirmed, failed) must fit a 375 px-wide screen with no horizontal scroll. Reuse the existing classes in `style.css` and add only what's needed.
5. **Use only browser features supported by the C7 browser list** (C7). Check support before using any newer browser feature, and don't add polyfills (that would break C2).
6. **Keep changes small and traceable** (C5, C6). One AC per change where possible. Don't refactor unrelated code. Normal-mode checkout (AC6) must keep working after every change.

As built (found in the code during Part 5 review):

7. **Every payment outcome goes in the `#payment-status` box with a `status-*` class** (`status-success`, `status-error`, `status-unconfirmed`). Add any new state the same way, so it inherits the 375 px layout (AC7).
8. **Keep the client time limit under AC1's 10 s.** `PAYMENT_TIME_LIMIT_MS` is 9500 in `public/app.js`. Don't raise it without changing AC1 in the spec first.
9. **One shared `public/app.js`, which detects the page by element id** (`#product-grid` = shop, `#payment-form` = checkout). Keep cart helpers shared, and keep the only `localStorage` key `rf-cart` (C3).

## Tools

| Tool | Type | What it does for this project |
|------|------|-------------------------------|
| `playwright` | MCP server (`.mcp.json`: `npx @playwright/mcp@latest`) | Drives a real browser against `http://localhost:3000` to check on-screen outcomes in peak and normal mode (AC1–AC5, AC7) |
| `/checkout-health` | Skill (`.claude/skills/checkout-health/`) | Times `POST /api/checkout` 3× and reports Passed/Failed against AC6's 3000 ms. Run with peak load **off** |

Start the app with `npm start` before using either. Put peak load back to OFF after any browser test.
