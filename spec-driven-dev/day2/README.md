# Spec-Driven Development · Day 2

## SDD Assignment · Part 2 of 5: Plan

**Stage 2 (Plan) · Easy** · Solution: [`retailflow/project-spec.md`](retailflow/project-spec.md#plan-review) (Plan Review + Change Log) and [`retailflow/CLAUDE.md`](retailflow/CLAUDE.md)

> `retailflow/` here is the **Day 2 snapshot** of the same spec. It's the Day 1 files plus this part's additions. Day 1's copy is kept as submitted.

### Goal

Use Claude Code plan mode to derive an implementation approach from your spec, check every step against your Constraints and Out of Scope list, and document the plan decision before any code is written.

### Scenario

Plan is the stage between spec and code. The spec from Part 1 defines what success looks like and what the solution must operate within. The Plan stage asks: given those boundaries, what is the approach? Answering this question before writing any code is what separates a disciplined workflow from an iterative one.

Claude Code's plan mode is designed for exactly this moment. When you activate plan mode by pressing `Shift+Tab` before typing, Claude Code presents a numbered list of steps it proposes to take before executing anything. Each step is a reviewable checkpoint. You read it against the spec: does this step stay within constraints? Does it avoid Out of Scope work? If yes, approve it. If no, reject it and state which boundary it crossed.

The Problem Statement, Goals, and Acceptance Criteria must remain unchanged. The Plan stage adds to the spec; it does not rewrite what was already agreed. Constraints may be extended if plan review reveals a gap (see the exception below).

One exception: if plan mode surfaces something the spec genuinely did not address (a constraint you forgot to write, a boundary that needs to be clearer), stop. Open `project-spec.md`, update it before approving the plan, and note the change in a `## Change Log` section at the bottom of the file. A constraint discovered during planning belongs in the spec, not in your head. A plan that reveals a spec gap is the plan mode working correctly.

### Your task

- A **Plan Review** section exists in `project-spec.md`, appended beneath the Acceptance Criteria section from Part 1
- The Plan Review names which Goal the proposed implementation approach addresses
- The Plan Review states the outcome as either **Approved** or **Rejected: [constraint name]**, nothing else
- If approved: no step in Claude Code's plan proposed work listed in Out of Scope or required changing something marked as a Constraint
- If rejected: the specific constraint that was violated is named precisely: which constraint, and which step in the plan crossed it

### In Claude Code

- Open Claude Code in the RetailFlow project directory and activate plan mode by pressing `Shift+Tab` before typing
- Reference the spec and ask Claude Code for a plan. Start your message with `@project-spec.md` to load the spec into context, then ask: *"Based on this project spec, propose an implementation approach for [Goal X]."* Starting with `@project-spec.md` grounds Claude Code's proposal in what was agreed, not in general best practice. Claude Code will display a numbered plan before doing anything
- Read each numbered step against your Constraints and Out of Scope list. For every step ask: does this propose changing something we marked off-limits, or working on something we deferred? For RetailFlow: if a Constraint says "no changes to the payment gateway integration" and a plan step adds a retry inside the gateway call, that is a violation
- Add a **Plan Review** section to `project-spec.md` beneath the Acceptance Criteria section. State which Goal was addressed, which plan step (if any) violated a constraint, and the outcome: Approved or Rejected: [constraint name]. If you updated the spec during this stage because plan review revealed a gap, add a one-line entry to a `## Change Log` section at the bottom of `project-spec.md`: what changed and why the plan review required it

### What to submit

Your updated `project-spec.md` with a Plan Review section appended beneath the Acceptance Criteria, stating which Goal was addressed and recording the outcome as Approved or, if rejected, Rejected: [constraint name] identifying both the constraint violated and the plan step that crossed it.

### Hints

- **What plan mode looks like:** When plan mode is active, Claude Code presents its proposed approach as a numbered list before taking any action. Each item is a step it intends to take. You read each step and decide: does this violate a spec boundary? If the plan is clean (no constraint broken, no Out of Scope work proposed) you approve it. If not, you reject it with a reason and Claude Code revises the approach.
- **How to check each step:** For every step in the plan, ask two questions: (1) Does this require touching something listed in my Constraints as off-limits? (2) Does this do work I listed in Out of Scope? A step that passes both questions is clean. A step that fails either is a violation: note the exact constraint name and reject the plan. Vague rejections ("this feels wrong") are not useful; named violations ("violates Constraint: no gateway changes") are.
- **A rejected plan is not a failure:** If Claude Code proposes a step that violates a constraint, the plan mode worked correctly: it surfaced a misalignment before any code was written. Rejecting a plan and documenting the reason is a better outcome than approving a plan that builds outside the spec's boundaries. The rejection is the value; the constraint check is the discipline.

---

## Plan Review summary

| Item | Result |
|------|--------|
| Goal addressed | **G2**: a visible outcome within 10 s of tapping Pay Now (covers AC1, AC2, AC5, AC6, AC7) |
| Plan | 7 steps: a 10 s client-side cancel on the payment request, a separate "could not be confirmed" message, the cart kept for retry, one new status style, and manual checks |
| Two-question check per step | All 7 clean. Nothing changes the payment processor (C1), no new dependencies (C2), no card data stored or logged (C3), no queueing or auto-retry (O4), no redesign (O6) |
| Left out on purpose | Server-side time limit (would break C1), auto-retry (O4), ops alerting (O2) |
| Spec gap found | The spec didn't say which browsers must be supported, and step 1 relies on a browser feature. **C7 added**, logged in `## Change Log`, plus a matching convention in `CLAUDE.md` |
| Unchanged, as required | Problem Statement, Goals and Acceptance Criteria (checked with `diff` against Day 1) |
| **Outcome** | **Approved** |

> The plan was written by Claude in this session from the brief's prompt, not in Claude Code plan mode inside the RetailFlow folder, because the starter app hasn't been built yet (waiting for approval). Once it exists, run the `Shift+Tab` prompt there and compare the steps.

## Status

- [x] Part 2 brief recorded
- [x] Plan Review appended beneath Acceptance Criteria, outcome **Approved**
- [x] Spec gap → C7 + Change Log entry
- [ ] Starter app built: **waiting for approval**
- [ ] Parts 3–5: **waiting for approval before any development**
