# Spec-Driven Development · Day 3

## SDD Assignment · Part 3 of 5: Build Your Diagnostic Skill

**Stage 3 (Implement · Instrument First) · Easy** · Solution: [`retailflow/.claude/skills/checkout-health/SKILL.md`](retailflow/.claude/skills/checkout-health/SKILL.md)

> `retailflow/` is the **Day 3 snapshot**: the Day 2 spec and `CLAUDE.md` (unchanged) plus the new skill.

### Goal

Build a `checkout-health` Claude Code skill that measures checkout response time, compares it to the threshold in your Acceptance Criteria, and reports a clear pass or fail. It is a repeatable diagnostic you will invoke in Parts 4 and 5.

### Scenario

Before doing anything else, open `@project-spec.md`. Every threshold, every metric and every pass/fail boundary in the skill you are about to build comes from the Acceptance Criteria section of the spec, not from what seems reasonable. The skill is the spec's Acceptance Criteria translated into a repeatable, automated measurement.

Before implementing the checkout fix, you need a consistent way to measure whether the fix worked. Manual browser testing tells you what you saw, once. A custom skill gives you something repeatable: type `/checkout-health` in Claude Code's chat and get a structured report every time, regardless of who runs it or when.

Writing the skill is also a precision exercise. The Output section forces you to state exactly what evidence will confirm an Acceptance Criterion from Part 1 is met: not what you hope to see, but what the running system will show. If your Acceptance Criteria say "checkout completes in under 3 seconds," the Output section should promise a response time in milliseconds and a verdict of Passed or Failed against that threshold. Vague output means the skill cannot be used as evidence in Part 5.

### Your task

- A file exists at `.claude/skills/checkout-health/SKILL.md` with a `name` field (`checkout-health`) and a `description` field in YAML frontmatter between `---` delimiters
- An **Output** section describes exactly what the skill produces: a plain-text report containing checkout response time in milliseconds, the threshold from your Acceptance Criteria, and a verdict of Passed or Failed. It names the specific Acceptance Criterion from `project-spec.md` that the threshold comes from (quote it directly)
- An **Input** section states how the skill is triggered (`/checkout-health`, no arguments required)
- A **Steps** section contains numbered instructions telling Claude Code to send a test request to the RetailFlow checkout endpoint, measure response time, compare it to the Acceptance Criteria threshold, and output the structured report. Each step is specific enough that a different person running the skill would get the same output
- A `## Test Result` section at the bottom of the SKILL.md records what Claude Code actually reported when the skill was invoked: response time, threshold, verdict, and any error or absence of response observed

### In Claude Code

- Ensure the RetailFlow app is running (`npm start` in the project directory) before invoking the skill
- In Claude Code's chat, type `/checkout-health` and press Enter. Claude Code will follow the Steps in your SKILL.md and produce the report described in the Output section
- Run the skill with peak load **off**. This is your pre-fix baseline
- Add a `## Test Result` section to the bottom of `SKILL.md` recording the baseline run. Include the response time and whether it passed or failed the Acceptance Criteria threshold

### What to submit

Your `.claude/skills/checkout-health/SKILL.md` with all four sections (frontmatter, Output, Input, Steps), a Test Result section recording the baseline invocation result (peak load off), and an Output section that names and quotes the specific Acceptance Criterion from `project-spec.md` that the threshold comes from.

### Hints

- **SKILL.md structure:** The frontmatter uses YAML between `---` delimiters, followed by standard markdown headings. Write the Output section first: state what the skill produces and in what format. Then write Steps to produce that output. Input is last: state the invocation command and note that no arguments are needed. Example frontmatter:
  ```yaml
  ---
  name: checkout-health
  description: Reports checkout response time and flags threshold breaches
  ---
  ```
- **Write the Steps section concretely:** Each step should name exactly what Claude Code must do. Vague steps produce vague output. Instead of "test the checkout endpoint," write: "1. Send a POST request to `localhost:3000/api/checkout` with payload `{"items": [{"id": 1}]}`. 2. Measure response time in milliseconds from request send to response received. 3. Compare to the threshold in `project-spec.md` Acceptance Criteria. 4. Output: response time, threshold, Passed or Failed."
- **The pre-fix result is the most valuable one:** Running the skill before the fix establishes a baseline. In Part 5 (Validate), you will run the skill again post-fix and compare. If the post-fix result shows a response time below the threshold where the pre-fix result was at or above it, you have direct evidence that the fix met the Acceptance Criteria. Note: do not run the skill with peak load on. In peak mode the server never responds and the skill will hang indefinitely. A pre-fix baseline you did not record cannot be reconstructed, so write it into the Test Result section now.

---

## How the skill maps to the spec

| Skill element | Value | From |
|---------------|-------|------|
| Threshold | **3000 ms** | **AC6**: "With peak load off, a payment shows the order confirmation with an order ID within 3 seconds, and the cart is empty afterwards." (quoted word for word in the Output section) |
| Pass rule | All 3 runs return HTTP 200 + `success: true` + a 6-character order ID, **and** the slowest run is < 3000 ms | AC6 ("order confirmation with an order ID") |
| Endpoint and payload | `POST http://localhost:3000/api/checkout` with `{"cart":[…one product…]}` | The starter-app prompt: `app.js` sends `{ cart: getCart() }`. The hint's `{"items":[…]}` doesn't match what the real app sends, so the skill uses the app's own shape |
| 3 runs, verdict on the slowest | Normal mode replies in 400–600 ms at random | One run could pass or fail by luck. The worst of three makes the verdict repeatable |
| 10-second cap per run | `curl --max-time 10` | The hint warns that peak mode makes the skill hang. The cap means it **can't** hang, and 10 s matches the spec's G2 / AC1 limit |
| Read-only | Never calls `/api/admin/toggle-peak` | The skill measures the app. It never changes the app's state |
| Section order | Frontmatter → Output → Steps → Input → Test Result | The hint's order: Output first, Input last |

### Checking the skill's command (stand-in server, not the baseline)

The exact `curl` command from **Steps** was run against a temporary stand-in server in `/tmp` that copies the starter app's checkout (400–600 ms reply, no reply in peak mode). This shows the instructions produce the values the Output section promises:

| Case | What came back | What the skill reports |
|------|----------------|------------------------|
| Normal mode, 3 runs | `200 0.508510` / `200 0.529637` / `200 0.551606`, each with `{"success":true,"orderId":"…"}` | 509 / 530 / 552 ms, slowest 552 ms, **Passed** |
| Peak mode | `exit=28`, timed out after 10 002 ms, 0 bytes | `no response`, **Failed**, "peak load may be on" |
| App not running | `exit=7` (connection refused) | **Failed**, "app not running on localhost:3000" |

These are **not** the Test Result. The assignment needs the skill run through `/checkout-health` against the real RetailFlow app, so `## Test Result` in the SKILL.md is marked pending until the starter app is built.

## Status

- [x] Part 3 brief recorded
- [x] `SKILL.md`: frontmatter, Output (quotes AC6), Steps, Input
- [x] Skill command checked against a stand-in server (normal, peak, app down)
- [ ] `## Test Result` (pre-fix baseline, peak load off): **needs the starter app, waiting for approval**
- [ ] Parts 4–5: **waiting for approval before any development**
