# Spec-Driven Development · Day 5

## SDD Assignment · Part 5 of 5: Close the Loop

**Stage 4 (Validate) · Advanced**

| Submission | File |
|------------|------|
| Final spec with the **Validation** section | [`retailflow/project-spec.md` → Validation (Part 5)](retailflow/project-spec.md#validation-part-5) |
| `CLAUDE.md`: Boundaries verified, Tools complete, Part 2–4 changes reflected | [`retailflow/CLAUDE.md`](retailflow/CLAUDE.md) |
| Raw evidence: skill output, browser test JSON, screenshots | [`evidence/`](evidence/) |

> `retailflow/` is the **final, closed** RetailFlow project: the fixed app plus the closed spec and `CLAUDE.md`.

### Goal

Run your skill and test the live application to verify each Acceptance Criterion against real evidence, update `CLAUDE.md` to reflect the as-built state, and close the spec, making it a permanent record of what was built and what gaps remain.

### Scenario

The Validate stage closes the SDD loop. The spec was written to prevent ambiguity during implementation. Now you check: does the implementation match what was agreed? Is every Acceptance Criterion from Part 1 satisfied by what was actually built and configured?

In this part you complete two things. First: validate the implementation against the spec. Every Acceptance Criterion from Part 1 gets a verdict of Satisfied, Partially Satisfied, or Not Yet Satisfied, backed by evidence from the running application. Second: close the spec by updating it and `CLAUDE.md` to reflect the as-built state. The spec should describe what was actually built: not the original plan, but the agreed and validated result.

When an Acceptance Criterion is Not Yet Satisfied, you face a deliberate decision: is the implementation wrong, or is the spec wrong? If the code simply did not meet a realistic, achievable criterion, the implementation needs to change. If the criterion itself proved wrong (too aggressive, measuring the wrong thing, or impossible within the agreed Constraints), the spec needs to change first. Revise the criterion, document why in the Change Log, and re-validate. Neither outcome is failure. The failure mode in SDD is leaving gaps undocumented: a spec that drifts away from reality without anyone recording why.

### Your task

- Review the `CLAUDE.md` written in Part 1. For each item in the **Boundaries** section, confirm it was respected during Part 4 by looking at the files changed. If any Boundary was relaxed (documented in the spec Change Log), update the Boundaries section to reflect the current agreed state
- Complete the **Tools** section in `CLAUDE.md`: name each MCP server configured in Part 4 and state in one line what it does for the project. This section was left as a placeholder in Part 1; it is now complete
- A **Validation** section appended to `project-spec.md` lists every Acceptance Criterion from Part 1, each marked Satisfied, Partially Satisfied, or Not Yet Satisfied with one sentence of evidence from the running application, not from what you expect to be true
- Every criterion marked Not Yet Satisfied includes a documented decision: *"Implementation change needed: [what specific change in the code would satisfy this]"* OR *"Spec change needed: [what the criterion would be revised to and why]"*. Choose one. Both are valid outcomes. A gap with a documented decision is a closed gap
- If the spec changed during Parts 2–4 (Change Log entries exist), confirm those changes are reflected in both `project-spec.md` and `CLAUDE.md`. The two files must stay in sync: a CLAUDE.md that contradicts the spec is a silent source of future misalignment

### In Claude Code

- Start a fresh Claude Code session in the RetailFlow project directory. Ask Claude Code: `@CLAUDE.md @project-spec.md Does the Boundaries section accurately reflect the Out of Scope items in the spec? List any conventions visible in the codebase that are not captured in CLAUDE.md's Conventions section.` Use the response to complete your CLAUDE.md review and make any updates before running validation
- Invoke the `/checkout-health` skill from Part 3: type `/checkout-health` in Claude Code's chat and record the response time and pass/fail verdict it reports. Compare this to the threshold in your Acceptance Criteria and use it as evidence in the Validation section
- Manually test the checkout hang scenario: click **Enable Peak Load** in the yellow bar at the top of the app, add an item to the cart, and attempt checkout. Verify that the missing timeout handling your spec describes is now resolved and the user experience matches your Acceptance Criteria from Part 1
- Update the Validation section in `project-spec.md` based on what you observed in the running application, not on what you expect to be true

### What to submit

Your updated `CLAUDE.md` with the Boundaries verified, Tools section completed, and any Part 2–4 spec changes reflected, plus your final `project-spec.md` with a Validation section completed from real testing. Every Acceptance Criterion must be marked, evidenced, and, if Not Yet Satisfied, accompanied by a documented decision: implementation change needed or spec change needed. A documented gap is a valid and complete outcome.

### Hints

- **Spec wrong or code wrong?** When a criterion is Not Yet Satisfied, ask one question first: could the implementation realistically meet this criterion with a specific change? If yes, the code is wrong: document what change is needed. If the criterion itself was set too high, measures the wrong thing, or proved impossible within the agreed Constraints, the spec is wrong. But change the spec deliberately: revise the criterion, explain why in the Change Log, and re-validate against the revised target.
- **CLAUDE.md mirrors the current spec:** `CLAUDE.md` was written from the spec in Part 1. If the spec changed during Parts 2–4 (a new constraint discovered in planning, an Out of Scope item that was moved in), `CLAUDE.md` needs to catch up. Check the Change Log in `project-spec.md`: for every spec change, ask whether `CLAUDE.md` needs updating too. A `CLAUDE.md` that contradicts the spec is a silent source of confusion for every future Claude Code session.
- **Not Yet Satisfied is not failure:** A criterion marked Not Yet Satisfied is a documented gap, not a sign the project failed. It means the spec told you what was needed, the implementation was measured against it, and the gap was found and recorded. That is SDD working correctly. The failure mode is undocumented gaps discovered months later.

---

## Results

### Validation: 7 Satisfied · 0 Partially · 2 Not Yet Satisfied

| AC | Verdict | Key evidence |
|----|---------|--------------|
| AC1 | ✅ | Outcome on screen at 9.6 s (9.55 s at 375 px) < 10 s |
| AC2 | ✅ | "May or may not have gone through… check your email" vs separate network-failure text |
| AC3 | ✅ | 3 taps → 1 request (pre-fix 3) |
| AC4 | ✅ | Counter 0s → 9s, once per second |
| AC5 | ✅ | Cart kept, Pay Now re-enabled, retry confirmed in 576 ms |
| AC6 | ✅ | `/checkout-health`: 551 / 570 / 440 ms, slowest 570 < 3000 → **Passed**. Browser: 471 ms, cart empty |
| AC7 | ✅ | 375 px: no horizontal scroll while pending or after the outcome |
| AC8 | ⏳ | **Implementation change needed:** record each attempt's outcome so the post-peak completion report can exist |
| AC9 | ⏳ | **Spec change needed:** count only same-attempt duplicates. The ops log can't tell repeat taps from deliberate retries. Proposed to the Product Owner and logged in the Change Log |

AC8 and AC9 are judged on production data after real peak events, which the training app can't produce. Both are recorded as closed gaps with a decision.

### CLAUDE.md review

| Check | Result |
|-------|--------|
| Boundaries vs Out of Scope | Identical (all 6 rows, checked by script). All respected by the fix, since only `app.js` and `style.css` changed. None relaxed, so no edits |
| Conventions not yet captured | 3 added from the as-built code: outcomes go in `#payment-status` with a `status-*` class, the time limit stays under 10 s (9500 ms), and one shared `app.js` uses the `rf-cart` key only |
| Tools | Complete: `playwright` MCP (browser checks for AC1–AC5, AC7) and `/checkout-health` skill (AC6 timing) |
| Change Log sync | C7 (Part 2) → Convention 5 ✓ · AC3 how-to-check (Part 4) → no CLAUDE.md impact ✓ · AC9 proposal (Part 5) → not applied, so nothing to sync yet ✓ |

> The CLAUDE.md review and validation were run by Claude in this session against the running app: the skill's exact `curl` steps, plus the Playwright browser test in real Chrome (`evidence/browser_check.py`), not a separate Claude Code CLI session. The commands in **In Claude Code** above repeat it on your machine.

## Status

- [x] Boundaries verified against the changed files
- [x] Tools section complete
- [x] Validation section: all 9 ACs marked with evidence, 2 gaps with decisions
- [x] Spec and `CLAUDE.md` in sync, spec closed
