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

## SDD Assignment · Part 1 of 5: Specify

**Stage 1 (Specify) · Intermediate** · Solution: [`retailflow/project-spec.md`](retailflow/project-spec.md) + [`retailflow/CLAUDE.md`](retailflow/CLAUDE.md)

### Goal

Write the complete project spec, derive a `CLAUDE.md` from it, and reproduce the checkout timeout bug firsthand. The spec and `CLAUDE.md` together are the foundation that governs every part that follows.

### Scenario

This is the first of a five-part assignment series. Each part covers one stage of the SDD workflow. Specify is the longest stage: it produces the entire written spec before any planning or implementation begins. A spec written upfront is not bureaucracy. It is the only document that stops "what does done look like?" from being answered at the sprint review instead of the sprint kick-off.

The spec has five sections, each answering a different question. The Problem Statement asks: who is hurting and what can they not do? Goals ask: what does success look like, exactly? Constraints ask: what must the solution operate within? Out of Scope asks: what are we explicitly not building in this phase? Acceptance Criteria ask: how will we know each goal was achieved? Write them in order. Each one builds on the last.

You are speccing US-01 from the RetailFlow case study: the checkout timeout that drops completion from 82% to 54% during peak sale events and costs £18K per event. Read the RetailFlow Case Study page before writing anything. Create a new file named `project-spec.md` in the RetailFlow project directory. All five assignments add to this single file.

### Section 1: Problem & context

- A file named `project-spec.md` exists in the RetailFlow project directory with a **Project** heading naming the project and its platform
- A **Team** section names at least two distinct roles and states the approximate team size
- A **Problem Statement** section opens with exactly one sentence naming the affected user group: not the system, not the team, the user
- The Problem Statement includes at least one data point (a number, a frequency, or a named business event) that shows why the problem matters now
- The Problem Statement contains no mention of a solution, a technology, or a proposed approach

### Section 2: Goals & boundaries

- A **Goals** section lists at least three goals, each naming a measurable outcome: a number, a percentage, or a named observable state
- No goal uses vague language such as "improve," "better," or "faster" without a measurable qualifier attached
- A **Constraints** section lists at least two real conditions the solution must operate within: existing tools, team size, compliance requirements, or infrastructure limits
- An **Out of Scope** section lists at least three items explicitly deferred, each with a one-line reason explaining why it was set aside
- No Out of Scope item duplicates or restates a Constraint. Constraints are conditions the solution lives within; Out of Scope items are work that was considered and deferred

### Section 3: Done state

- An **Acceptance Criteria** section lists at least five criteria, each answerable yes or no by inspecting the live system or a delivered artifact. No criterion requires an opinion or a user survey
- Each Acceptance Criterion maps to at least one Goal. No criterion is orphaned from the spec's stated outcomes
- No Acceptance Criterion names an implementation technology, algorithm, or vendor. Criteria describe outcomes, not approaches

### Section 4: Observe, audit, derive _(the section title wasn't visible in the photo)_

- _[Set up the RetailFlow starter app with]_ Claude Code. The app must start successfully before you continue
- Open the app in a browser, click **Enable Peak Load** in the yellow bar at the top, add an item to the cart, and attempt checkout. The payment spinner runs indefinitely with no feedback, because the checkout has no timeout. This is the bug you are speccing
- Add an `## App Observations` section at the bottom of `project-spec.md`: one paragraph describing what the user sees during the checkout failure (the spinner, the absence of feedback, and any duplicate-submit risk)
- Use Claude Code to audit your spec before finalising it. Reference it with `@project-spec.md` and ask: *"Review this spec. Are the Goals measurable — do they include numbers? Are the Acceptance Criteria answerable yes or no without an opinion? Are any items in Constraints actually preferences rather than hard limits?"* Use Claude Code's feedback to sharpen any weak sections
- Create a `CLAUDE.md` at the RetailFlow project root. Add a **Boundaries** section: copy each Out of Scope item exactly as written in the spec, with the same reason. Add a **Conventions** section with at least two code-quality instructions derived from your Constraints. Add a **Tools** section with the placeholder text: *TBD — to be populated in Part 4.* Claude Code loads this file at the start of every session, so it encodes the spec's boundaries and conventions into Claude Code's working context before any code is written

### What to submit

A `project-spec.md` containing all five spec sections (Problem Statement, Goals, Constraints, Out of Scope, Acceptance Criteria), a Team section, and an App Observations section. Also a `CLAUDE.md` at the RetailFlow project root with Boundaries (from Out of Scope), Conventions (from Constraints), and a Tools placeholder. These two files travel together: every part that follows depends on both.

### Hints

- **Start with people, not systems:** The first sentence of a good Problem Statement names a user group and a broken experience, not a technical shortcoming. "Mobile shoppers cannot complete checkout during peak sale events" is a Problem Statement. "The payment endpoint has no timeout handling" is a technical observation. Write the user's experience, not the system's failure.
- **Goals need a number:** "Reduce checkout abandonment" is a direction. "Restore checkout completion to 80% or above during peak sale events within 60 days of deployment" is a goal. The baseline for RetailFlow is a 28-point drop from 82% to 54% during peak events. Your goal should state the target rate and the timeline, not just a direction.
- **Write criteria you can actually test:** A useful test: read each Acceptance Criterion aloud and ask "can I check this yes or no by looking at the running app right now?" If the answer is "it depends" or "kind of," it is not a criterion, it is an aspiration. "Checkout completes in under 3 seconds during peak load" is testable. "Checkout feels fast" is not. If you find yourself writing criteria that need an opinion, return to your Goals.

### Spec review (refinement pass)

Claude reviewed the spec against the audit questions and every checklist item above, then fixed what came up:

| Check | Result |
|-------|--------|
| Project heading names the project and platform | ✅ "RetailFlow", a multi-retailer e-commerce platform |
| Team: ≥ 2 roles + size | ✅ 6 roles, about 8 engineers |
| Problem Statement opens with exactly one sentence naming the user group | ✅ "Mobile shoppers on RetailFlow cannot reliably complete checkout during Friday–Sunday peak sale events." |
| Data points in the Problem Statement | ✅ 82% → 54%, £18K/event, 4 events/month, £72K/month, every Monday, every peak weekend |
| No solution or technology in the Problem Statement | ✅ Script check found none (no "timeout", "server", "API", "spinner" and so on) |
| ≥ 3 measurable goals, no vague words | ✅ 5 goals, each with a number, percentage or deadline. No "improve", "better" or "faster" |
| Constraints are hard limits, not preferences | ✅ 6, each with a reason it can't be relaxed: third-party processor, existing stack, PCI-DSS, 375 px mobile, no peak-weekend deploys, team capacity |
| ≥ 3 Out of Scope items with reasons, none restating a constraint | ✅ 6 items. Scaling (O1) and backup provider (O4) are deferred *work*; "processor is outside our control" (C1) is a *condition* |
| ≥ 5 yes/no ACs, each mapped to a goal, no technology named | ✅ 9 ACs, coverage table maps every goal, script check found no technology terms |
| `CLAUDE.md` Boundaries copy Out of Scope exactly | ✅ All 6 rows verified identical by script |
| `CLAUDE.md` Conventions: ≥ 2 from Constraints | ✅ 5 conventions, each tagged with its constraint (C1–C6) |
| `CLAUDE.md` Tools placeholder | ✅ "TBD: to be populated in Part 4." |

**Fixed during review:** the first draft of AC2 told shoppers they "have not been charged twice". That clashed with AC5, which lets them retry after an unconfirmed payment: if the first payment did go through, a retry *could* create a second charge. AC2 now says the payment "may or may not have gone through" and tells them to check for a confirmation email before retrying. G3 and AC9 are narrowed to duplicates from **repeat taps during a single attempt**, which this phase can actually guarantee. Duplicates from deliberate retries need server-side de-duplication, which falls under the deferred backend work (O4).

> This review was done by Claude in this session against the course's audit questions, not by running `@project-spec.md` through Claude Code in the RetailFlow folder. Once the app exists, run the course's audit prompt there too.

---

## Status

- [x] Case study recorded
- [x] Starter app setup prompt and "what the app includes" recorded
- [x] Part 1 spec docs: `project-spec.md` (5 sections + Team) and `CLAUDE.md` (Boundaries, Conventions, Tools placeholder), reviewed and refined
- [ ] Starter app built: **waiting for approval**
- [ ] App Observations section: needs the running app (after approval)
- [ ] Parts 2–5: **waiting for approval before any development**
