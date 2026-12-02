# Spec-Driven Development · Day 1

## Case Study: Meet RetailFlow

**Spec-Driven Development · Case Study**

RetailFlow is a fictional e-commerce platform used as the reference scenario across all five SDD assignments. Every learner sets up and runs the RetailFlow starter app, and the hands-on Claude Code tasks in each part are built around it, even if you are speccing a real workplace project.

| 120K | 8K | 40+ | 8 | 4× |
|------|----|-----|---|----|
| Registered customers | Monthly active users | Independent retailers | Engineering team members | Peak sale events per month |

### The people behind the platform

| Person | Role | Context |
|--------|------|---------|
| **Sam** _(this challenge)_ | Mobile Shopper | Shops on the RetailFlow app during lunch breaks and evenings. Regularly joins flash sale events and expects checkout to be fast, clear, and reliable, especially when she's competing with other shoppers for limited stock. |
| **Priya** | Warehouse Manager | Manages stock across three warehouse locations for a mid-sized RetailFlow retailer. Relies on the retailer portal to confirm live availability before dispatching pick lists. Delays in stock data cause costly mis-picks. |
| **Marcus** | Store Admin | Manages product listings, pricing, and promotions for a RetailFlow retailer. Runs weekly bulk pricing updates through the retailer portal and depends on immediate validation before changes go live. |

---

## Assignment focus: US-01 · Sam (Mobile Shopper)

### Checkout Hangs Under Peak Load

| £18K | 82% → 54% | None |
|------|-----------|------|
| **Estimated revenue lost per peak event**<br>4 events/month · £72K monthly exposure | **Checkout completion rate during peak traffic**<br>28 percentage-point drop under load | **Client-side timeout handling in the current checkout**<br>The fetch hangs until the user gives up |

During RetailFlow's Friday–Sunday peak sale events, checkout completion drops from 82% to 54%. Under peak load the checkout has no timeout handling. Payment confirmation requests hang indefinitely, leaving the app showing a spinner with no feedback, no error state, and no way to cancel. Sam, and users like her, abandon their cart after a few seconds, assuming the charge failed.

The problem compounds. Because there is no clear failure response, some users submit the payment twice. The ops team manually voids duplicate charges every Monday morning. Support volumes spike every peak weekend, and no automated alerting exists to flag the degradation while it is happening.

### Specific pain points

- **No timeout handling:** the checkout fetch never resolves under peak load, leaving the spinner running with no time limit and no way to cancel.
- **No partial-failure state:** users cannot confirm whether a charge was processed.
- **Duplicate charge disputes** require manual ops intervention after every peak event.
- **No degraded-mode fallback:** checkout is either fully available or silently failing.

---

## How US-01 maps to the five assignments

The five assignments cover four SDD stages. Each adds one section to a single **`project-spec.md`** and includes a hands-on Claude Code task. You observe, build, implement, and validate directly against the running app. Set up the RetailFlow starter app before beginning Part 1.

| Part | Stage | Title | What you do |
|------|-------|-------|-------------|
| 1 | Specify | **Write the Full Spec** | Document the problem, team, goals, constraints, scope, and acceptance criteria. Then observe the checkout hang firsthand in the running app: the spinner runs indefinitely because the checkout has no timeout. |
| 2 | Plan | **Review the Approach** | Use Claude Code plan mode to derive an implementation approach from the spec, check each step against constraints and scope, and record the plan decision. |
| 3 | Skill | **Build Your Diagnostic Skill** | Write a `checkout-health` Claude Code skill that measures checkout response time and reports pass/fail against the spec threshold. This is your repeatable validation tool for Parts 4 and 5. |
| 4 | Implement | **Configure & Implement** | Write the MCP configuration, then give Claude Code the spec and implement the checkout fix, approving only changes traceable to an acceptance criterion. |
| 5 | Validate | **Close the Loop** | Write the `CLAUDE.md` derived from the spec, then verify each acceptance criterion against real behaviour using the skill and manual testing. |

---

## RetailFlow starter app

Setup prompt (input): [`starter-app-prompt.md`](starter-app-prompt.md)

### What the app includes

| ✅ What works | ⚠️ Broken by design: do not fix yet |
|--------------|--------------------------------------|
| **Product listing:** 6 items with price, description, and Add to Cart | **No timeout on the checkout fetch:** spinner runs indefinitely under peak load |
| **Cart:** add items, view totals, proceed to checkout | **Pay Now button stays active after click:** duplicate submissions are possible |
| **Checkout form:** name, email, card number fields | **No timeout-specific error state:** only a generic network failure message exists |
| **Order confirmation** on successful payment (normal mode) | **No elapsed time shown or estimated wait:** user has no signal that something is wrong |
| **Simulation toggle bar:** switch peak load on/off while the app is running | |

---

## Status

- [x] Case study recorded
- [x] Starter app setup prompt and "what the app includes" recorded
- [ ] Starter app built: **waiting for approval**
- [ ] Part 1 onward: **waiting for approval before any development**
