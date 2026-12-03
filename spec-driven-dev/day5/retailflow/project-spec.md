# Project: RetailFlow (Checkout Reliability During Peak Sale Events, US-01)

**Platform:** RetailFlow, a multi-retailer e-commerce platform (shopper web and mobile app plus retailer portal)
**User story:** US-01 · Sam, Mobile Shopper · "Checkout hangs under peak load"
**Spec status:** **Closed.** All 5 parts complete (Specify, Plan, Skill, Implement, Validate). This file is the record of what was built and what gaps remain

---

## Team

Approximate size: **8 engineers**, plus the operations and support staff who deal with the fallout today.

| Role | Responsibility in this project |
|------|--------------------------------|
| Product Owner | Owns US-01, agrees the goals and signs off acceptance |
| Frontend Engineers | Shopper checkout experience (checkout page and payment flow) |
| Backend Engineer | Checkout and payment API that the shopper app calls |
| QA Engineer | Verifies each acceptance criterion, in both normal and peak-load mode |
| Operations | Voids duplicate charges every Monday after peak events, and owns the duplicate-charge log |
| Customer Support | Handles the spike of "was I charged?" contacts every peak weekend |

---

## Problem Statement

Mobile shoppers on RetailFlow cannot reliably complete checkout during Friday–Sunday peak sale events.

During these events the checkout completion rate falls from **82% to 54%**, a 28-percentage-point drop. That costs an estimated **£18K in lost revenue per event**, and with **4 peak events a month** the exposure is **£72K a month**. After tapping **Pay Now**, a shopper like Sam sees an endless loading indicator: no message, no sign of progress, and no way to cancel. Within a few seconds she can't tell whether she has been charged, so she either abandons the cart or pays again.

Shoppers who pay twice are charged twice. The operations team voids those duplicate charges by hand **every Monday morning after a peak weekend**. Customer support volume spikes **every peak weekend**, and nobody finds out the experience has degraded until shoppers complain.

---

## Goals

| ID | Goal | Baseline | Target |
|----|------|----------|--------|
| **G1** | Peak-event checkout completion rate reaches **80% or above** within **60 days of deployment** | 54% during peak events (82% normally) | ≥ 80% |
| **G2** | Every payment attempt ends in a **definite outcome the shopper can see** (confirmed, failed, or "not confirmed yet") within **10 seconds** of tapping Pay Now, including during peak load | No outcome: waits forever | 100% of attempts get an outcome within 10 s |
| **G3** | **Zero** duplicate charges caused by **repeat taps during a single payment attempt**, across the **first 4 peak events** after deployment | Duplicates voided by hand after every peak event | 0 |
| **G4** | While a payment is pending, the shopper sees **elapsed waiting time, updated every second**, from the moment they tap Pay Now | Static loading indicator, no time shown | Visible and updating every second |
| **G5** | In normal (non-peak) conditions, checkout still shows the order confirmation **within 3 seconds**, with the cart cleared | Confirmation in about 0.5 s | No regression: ≤ 3 s |

---

## Constraints

| ID | Constraint | Why it's a hard limit |
|----|-----------|-----------------------|
| **C1** | **The payment processor is outside the team's control.** Under peak load it may never respond, and its behaviour can't be changed or configured in this phase. | Third-party dependency. The solution has to cope with a processor that stays silent. |
| **C2** | **Existing stack only:** Node.js + Express backend and plain HTML/CSS/JavaScript frontend. No new runtime dependencies or frameworks. | The team's current tooling and skills. Adding dependencies needs an architecture review the timeline doesn't allow. |
| **C3** | **Card details (number, expiry, CVV) must never be stored in the browser or written to logs.** | PCI-DSS compliance. |
| **C4** | **The checkout must stay fully usable on a 375 px-wide mobile screen.** | Sam and most peak-event shoppers use the mobile app. |
| **C5** | **No releases from Friday to Sunday during peak events.** Deploys happen Monday–Thursday only. | 4 peak weekends a month. A deploy during an event would put live revenue at risk. |
| **C6** | **Team capacity: about 8 engineers, shared with other platform work.** | The fix has to fit existing capacity, with no new hires or contractors. |
| **C7** | **Supported browsers: the current and previous major versions of Safari on iOS and Chrome on Android, plus current desktop Chrome, Safari, Firefox and Edge.** _(added in Part 2, see Change Log)_ | These cover the mobile shoppers the fix is for. Anything a fix relies on in the browser must work in all of them. |

---

## Out of Scope

| ID | Deferred item | Why it was set aside |
|----|---------------|----------------------|
| **O1** | Scaling checkout infrastructure to handle peak traffic (more servers, load balancing, caching) | Needs capacity planning by the platform team. This phase fixes what the shopper experiences when checkout is slow, not the slowness itself. |
| **O2** | Automated alerting and dashboards that flag checkout degradation to ops in real time | Separate observability project, planned once the shopper-facing fix is live. |
| **O3** | Automatically refunding or voiding duplicate charges that have already happened | Historical clean-up is an ops/finance process. This phase stops new duplicates. |
| **O4** | Degraded-mode fallback (queueing orders for later, switching to a backup payment provider) | Needs new backend and provider agreements. Phase 1 gives the shopper a clear outcome instead. |
| **O5** | Retailer portal issues for Priya (live stock data) and Marcus (bulk pricing validation) | Different user stories with different users, specced separately. |
| **O6** | Redesigning the checkout page layout or visual style | US-01 is about reliability and feedback, not appearance. A redesign would widen the scope and the testing load. |

---

## Acceptance Criteria

Each criterion is answered **yes or no** by checking the running app or a delivered artifact.

| ID | Criterion | Goal | How to check |
|----|-----------|------|--------------|
| **AC1** | With peak load **on**, within **10 seconds** of tapping Pay Now the loading indicator is gone and a message says the payment **could not be confirmed**. | G2 | Running app, stopwatch |
| **AC2** | That "could not be confirmed" message is **different from** the network-failure message. It says the payment **may or may not have gone through** and tells the shopper to **check for a confirmation email before trying again**. | G2, G3 | Running app: compare the two messages |
| **AC3** | Tapping Pay Now **repeatedly** during one attempt results in **exactly one** payment request reaching the server. | G3 | Count of payment requests reaching the server during a test (browser network log, or a server request log if one exists) |
| **AC4** | While a payment is pending, an **elapsed-time counter** is visible and goes up **once per second**, starting from the tap. | G4 | Running app, watch the counter |
| **AC5** | After a "could not be confirmed" outcome, the **cart still holds the same items** and Pay Now works again, so the shopper can retry without re-adding products. | G1, G2 | Running app |
| **AC6** | With peak load **off**, a payment shows the **order confirmation with an order ID within 3 seconds**, and the cart is empty afterwards. | G5 | Running app, stopwatch |
| **AC7** | On a **375 px-wide** screen, the pending, confirmed and "could not be confirmed" states are all fully visible with no horizontal scrolling. | G2, G4 | Browser device mode at 375 px |
| **AC8** | The checkout completion report for the **first peak event after deployment** shows **≥ 80%** completion, and the 60-day report confirms it. | G1 | Analytics report (delivered artifact) |
| **AC9** | The ops duplicate-charge log for the **first 4 peak events** after deployment shows **zero** duplicates from repeat taps within a single attempt. | G3 | Ops duplicate-charge log |

### Goal coverage

| Goal | Covered by |
|------|-----------|
| G1 | AC5, AC8 |
| G2 | AC1, AC2, AC5, AC7 |
| G3 | AC2, AC3, AC9 |
| G4 | AC4, AC7 |
| G5 | AC6 |

---

## Plan Review

**Goal addressed:** **G2**: every payment attempt ends in a definite outcome the shopper can see (confirmed, failed, or "not confirmed yet") within **10 seconds** of tapping Pay Now, including during peak load. The plan targets **AC1, AC2, AC5, AC6 and AC7**.

**Prompt (plan mode, `Shift+Tab`):** `@project-spec.md Based on this project spec, propose an implementation approach for G2.`

### Proposed plan

1. In `public/app.js` → `handlePayment`, create an `AbortController` for each payment attempt and pass its `signal` to the `POST /api/checkout` request.
2. When Pay Now is tapped, start a **10-second** timer. When it fires, abort the request.
3. In the error handler, tell the two failures apart. An **abort** shows the new "could not be confirmed" message (AC1, AC2 wording). A **network failure** keeps the existing "Payment failed. Please try again." message.
4. Clear the timer as soon as any response or error arrives, so a normal-mode payment (about 0.5 s) is never cut off (AC6).
5. On a "could not be confirmed" outcome, hide the spinner, **leave the saved cart untouched**, and let Pay Now be used again (AC5).
6. Add one `status-unconfirmed` style to `style.css` (amber), reusing the existing payment-status box. Check it at 375 px (AC7).
7. Verify by hand: peak load **on** shows the message in ≤ 10 s; peak load **off** shows the confirmation in ≤ 3 s; the two failure messages are different.

### Step-by-step check

| Step | (1) Touches anything a Constraint puts off-limits? | (2) Does Out of Scope work? | Verdict |
|------|----------------------------------------------------|-----------------------------|---------|
| 1 | No. Uses a feature built into the browser, so no new dependency (C2). It relies on browser support, which the spec didn't define: **gap → C7 added** | No | ✅ Clean |
| 2 | No. The time limit is client-side only, and the server/processor is unchanged (C1) | No | ✅ Clean |
| 3 | No. The error handler must not log form fields; only the error type is used (C3) | No | ✅ Clean |
| 4 | No | No | ✅ Clean |
| 5 | No. Only the cart stays in browser storage; card fields are never saved (C3) | No. No queueing or automatic retry (O4) | ✅ Clean |
| 6 | No. Fits the 375 px screen (C4) | No. One new status colour, no layout or style redesign (O6) | ✅ Clean |
| 7 | No | No | ✅ Clean |

**Deliberately left out of the plan:** a server-side time limit on `/api/checkout` (would break **C1**), automatic retries after a timeout (**O4**, and it risks duplicate charges against G3), and alerting ops when timeouts spike (**O2**).

**Constraint violated:** none.

**Outcome:** Approved

---

## Implementation (Part 4)

### Tooling decision: Playwright MCP

**Why browser automation:** **AC1** ("within 10 seconds of tapping Pay Now the loading indicator is gone and a message says the payment could not be confirmed") can only be judged by watching the checkout **screen**. In peak mode the server never answers, so the `checkout-health` skill (which times the server) has nothing to measure, and it can't see the spinner, the message or the button. AC2, AC3, AC4, AC5 and AC7 are also on-screen outcomes. That is why **Playwright MCP** was added: it traces to AC1 first, then to AC2–AC5 and AC7.

**Config:** project-level [`.mcp.json`](.mcp.json): server `playwright`, command `npx`, args `["@playwright/mcp@latest"]`. No API keys or environment variables. The server launches a local browser.

### Pre-fix observation (Playwright, peak load ON)

Prompt: *"Navigate to localhost:3000, click Enable Peak Load, add Trail Running Shoes to the cart, proceed to checkout, fill in the form, click Pay Now, wait 15 seconds and tell me exactly what appears on screen."*

- **What the user sees:** a spinner and "Processing payment..." from 0 s to 15 s, unchanged (also unchanged after 12 s at 375 px).
- **Did the spinner resolve?** No.
- **Any error?** None: no message, no elapsed time, no cancel option.
- **Duplicate risk:** Pay Now stayed enabled. Two extra taps sent **3 payment requests** in total.
- **Cart:** still saved, with nothing telling the shopper whether they'd been charged.
- **Normal mode (peak off) for comparison:** "Order confirmed! Your order ID is HSUUV6." after **590 ms**.

### Changes: each file traced to an Acceptance Criterion

| File | Change | AC |
|------|--------|----|
| `public/app.js` | Cancel the payment request in the browser after **9.5 s** (`AbortController`), so the outcome is on screen inside the 10 s limit | **AC1** |
| `public/app.js` | When the request is cancelled, show "We couldn't confirm your payment. It may or may not have gone through. Check your email for an order confirmation before trying again. Your cart has been kept." This is separate from the unchanged network-failure message | **AC2** |
| `public/app.js` | Disable Pay Now and ignore repeat submits while an attempt is pending | **AC3** |
| `public/app.js` | "Processing payment... Ns" counter, updated every second from the tap | **AC4** |
| `public/app.js` | On "could not be confirmed": cart left as is, Pay Now enabled again | **AC5** |
| `public/app.js` | Success path unchanged (confirmation + order ID, cart cleared). Pay Now stays disabled after a confirmed order | **AC6** |
| `public/style.css` | `.status-unconfirmed` (amber), reusing the payment-status box, plus a disabled Pay Now style. No layout change (O6) | **AC1, AC2, AC3, AC7** |

**Not changed:** `server.js` (the payment processor stand-in, **C1**), `package.json` (no new dependencies, **C2**). No card data is stored or logged (**C3**). `AbortController` is supported by every browser in **C7**.

**Beyond the Part 2 plan:** that plan covered **G2** only. AC3 (disable Pay Now) and AC4 (elapsed counter) were added in implementation because they are Acceptance Criteria in this spec. Both passed the same two-question check: no Constraint touched, no Out of Scope work.

### Post-fix result (same Playwright test, peak load ON)

- **Spinner:** shown with "Processing payment... 0s → 9s", counting up once per second. Pay Now **disabled** throughout.
- **Outcome:** at **9.55 s** (9.61 s at 375 px) the spinner is replaced by the amber "We couldn't confirm your payment…" message, inside the 10 s bound in AC1.
- **Duplicates:** two extra taps → **1 payment request** in total (was 3).
- **After the outcome:** cart still holds Trail Running Shoes. Pay Now enabled again.
- **375 px:** pending and outcome states fully visible, no horizontal scroll.
- **Peak load OFF:** "Order confirmed! Your order ID is WP73AR." after **458 ms**, cart empty.
- **Network failure** (request blocked): "Payment failed. Please try again." Different from the AC2 message.
- **Through the Playwright MCP server itself** (34 tool calls, 0 errors): 6 s after Pay Now the snapshot shows `button "Pay Now" [disabled]` and "Processing payment... 6s". After `browser_wait_for 15` it shows "We couldn't confirm your payment." and an enabled Pay Now.

Evidence: `spec-driven-dev/day4/evidence/` (`pre-fix/`, `post-fix/`, scripts and screenshots).

---

## App Observations

With **Peak Load** enabled, I added Trail Running Shoes to the cart, filled in the payment form and tapped **Pay Now**. The payment area showed a spinning circle and the text "Processing payment..." and **nothing else changed**: 15 seconds later the screen was identical (12 seconds at 375 px wide). There was no error message, no elapsed time and no way to cancel. **Pay Now stayed blue and clickable** the whole time. Tapping it twice more sent **two more payment requests (3 in total)**, each of which would be a separate charge if the processor later answered. That is the duplicate-submit risk. The cart was still saved, so nothing on screen told the shopper whether they had been charged. With peak load off, the same flow showed "Order confirmed! Your order ID is …" after 590 ms. _(Observed 2026-12-03 in the running starter app, using a scripted Playwright browser run; screenshots are in `spec-driven-dev/day4/evidence/pre-fix/`.)_

## Validation (Part 5)

Validated **2026-12-03** against the running app (`npm start`, fixed version), using `/checkout-health` (peak load off) and the Playwright browser test (peak load on and off, 1280 px and 375 px). Evidence: `spec-driven-dev/day5/evidence/`.

**`/checkout-health` result (post-fix, peak load off):** 551 ms, 570 ms, 440 ms → slowest **570 ms** vs **3000 ms** threshold (AC6) → **Passed**. Pre-fix baseline was 479 ms slowest, also Passed: normal mode was never the broken part.

| AC | Verdict | Evidence from the running app | Decision |
|----|---------|-------------------------------|----------|
| **AC1** | ✅ Satisfied | With peak load on, the spinner was replaced by "We couldn't confirm your payment." at **9.6 s** (9.55 s at 375 px) after tapping Pay Now, inside the 10 s limit. | — |
| **AC2** | ✅ Satisfied | The message says the payment "may or may not have gone through" and to "check your email for an order confirmation before trying again". A blocked request still shows the different "Payment failed. Please try again." | — |
| **AC3** | ✅ Satisfied | Tapping Pay Now 3 times during one attempt sent **exactly 1** payment request (pre-fix: 3). The button showed as disabled the whole time. | — |
| **AC4** | ✅ Satisfied | "Processing payment... Ns" counted **0s, 1s … 9s**, one step per second from the tap, in both viewports. | — |
| **AC5** | ✅ Satisfied | After "could not be confirmed", the cart still held Trail Running Shoes and Pay Now was enabled. Once peak load was turned off, tapping it again confirmed order 7OK7JF in 576 ms. | — |
| **AC6** | ✅ Satisfied | With peak load off, the browser showed "Order confirmed! Your order ID is ROUH7K." after **471 ms** with the cart empty, and `/checkout-health` reported 570 ms slowest → Passed. | — |
| **AC7** | ✅ Satisfied | At **375 px** wide, both the pending state (5 s screenshot) and the "could not be confirmed" state were fully visible, with no horizontal scroll (`scrollWidth ≤ clientWidth` in both). | — |
| **AC8** | ⏳ Not Yet Satisfied | There is no completion report yet: the app hasn't been through a peak event since deployment, and it records nothing a completion-rate report could be built from. | **Implementation change needed:** record each checkout attempt's outcome (confirmed / could not be confirmed / failed; never card data, C3) so the completion-rate report for the first post-deployment peak event can be produced. This is outcome counting for one report, not the real-time alerting deferred in O2. |
| **AC9** | ⏳ Not Yet Satisfied | No post-deployment peak events have happened, so the ops duplicate-charge log has nothing to show yet. | **Spec change needed:** revise AC9 to "zero duplicate charges where both charges came from the same checkout attempt", checked against per-attempt payment records. The ops duplicate-charge log can't tell a repeat tap (which G3 covers) from a deliberate retry after "could not be confirmed" (which G3 excludes). As written, AC9 could fail for something this phase never promised to fix. _Proposed to the Product Owner, who owns the criteria. Not applied until signed off (see Change Log)._ |

**Summary:** 7 Satisfied · 0 Partially Satisfied · 2 Not Yet Satisfied (both with a documented decision). Everything this phase can show in the running app is satisfied. The two open items depend on production data after real peak events.

### Boundaries check (CLAUDE.md, against the files changed in Part 4)

The fix changed only `public/app.js` and `public/style.css` (`git diff c738a3b b12ac77`).

| Boundary | Respected? | Why |
|----------|-----------|-----|
| O1 Scaling infrastructure | ✅ | `server.js` unchanged. No servers, caching or load balancing added |
| O2 Alerting / dashboards | ✅ | Nothing reports to ops |
| O3 Refunding past duplicates | ✅ | No refund or void logic |
| O4 Degraded-mode fallback | ✅ | No queueing, backup provider or automatic retry. Retrying is the shopper's choice |
| O5 Retailer portal | ✅ | No portal files exist or were touched |
| O6 Checkout redesign | ✅ | Layout unchanged. One amber status style and a faded disabled button only |

No boundary was relaxed (the Change Log has no Out of Scope changes), so CLAUDE.md's Boundaries section stays as written.

---

## Change Log

- **2026-12-02 · Part 2 (Plan):** Added **C7 (supported browsers)**. Plan step 1 relies on the browser's built-in way to cancel a request, but the spec never said which browsers must be supported. Plan review needed that limit written down before approving.
- **2026-12-03 · Part 4 (Implement):** AC3's "How to check" changed from "Server request log during a test" to counting payment requests reaching the server. The starter app has no server request log, and adding one would change `server.js` (C1). The criterion itself is unchanged.
- **2026-12-03 · Part 5 (Validate):** Validation section added (7 Satisfied, 2 Not Yet Satisfied). **AC9 revision proposed, not applied:** count only duplicates from the same checkout attempt, because the ops log can't separate repeat taps from deliberate retries. Waiting for Product Owner sign-off. `CLAUDE.md` Conventions gained three as-built rules (7–9), with no spec impact.
