# Project: RetailFlow (Checkout Reliability During Peak Sale Events, US-01)

**Platform:** RetailFlow, a multi-retailer e-commerce platform (shopper web and mobile app plus retailer portal)
**User story:** US-01 · Sam, Mobile Shopper · "Checkout hangs under peak load"
**Spec status:** Part 1 (Specify) and Part 2 (Plan) complete · Parts 3–5 will be added to this file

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
| **AC3** | Tapping Pay Now **repeatedly** during one attempt results in **exactly one** payment request reaching the server. | G3 | Server request log during a test |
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

## App Observations

With **Peak Load** enabled, I added Trail Running Shoes to the cart, filled in the payment form and tapped **Pay Now**. The payment area showed a spinning circle and the text "Processing payment..." and **nothing else changed**: 15 seconds later the screen was identical (12 seconds at 375 px wide). There was no error message, no elapsed time and no way to cancel. **Pay Now stayed blue and clickable** the whole time. Tapping it twice more sent **two more payment requests (3 in total)**, each of which would be a separate charge if the processor later answered. That is the duplicate-submit risk. The cart was still saved, so nothing on screen told the shopper whether they had been charged. With peak load off, the same flow showed "Order confirmed! Your order ID is …" after 590 ms. _(Observed 2026-12-03 in the running starter app, using a scripted Playwright browser run; screenshots are in `spec-driven-dev/day4/evidence/pre-fix/`.)_

---

## Change Log

- **2026-12-02 · Part 2 (Plan):** Added **C7 (supported browsers)**. Plan step 1 relies on the browser's built-in way to cancel a request, but the spec never said which browsers must be supported. Plan review needed that limit written down before approving.
