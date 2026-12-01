# Skills Library Proposal

**Team:** 8 engineers  **Author:** Senior Developer  **Status:** Proposal

## Problem

The team runs five workflows by hand in Claude Code every week. Each developer writes their own prompt, so the same task produces reviews, docs and reports of different depth and format, and new joiners rely on an outdated Slack message. This proposal moves each workflow to the right persistence layer so that every engineer gets the same result from the same request.

## How the Persistence Layer Was Chosen

| Layer | Use it when… | Shared with team? | Loaded |
|-------|--------------|-------------------|--------|
| **Skill** | The workflow is a repeatable, multi-step task run **on demand** that produces an artifact | Yes (committed) | Only when invoked |
| **CLAUDE.md** | Claude should **always know** this, in every conversation, without being asked | Yes (committed) | Every session |
| **Memory** | A **personal** preference for one developer | No (per user) | Every session, that user only |

The deciding question is: *"Does this need to be invoked on demand, or should Claude always know it?"*

---

## Section 1 — Skill Inventory

### Summary

| # | Workflow | Name | Layer |
|---|----------|------|-------|
| 1 | Code review | `generate-code-review` | Skill |
| 2 | API documentation | `generate-api-docs` | Skill |
| 3 | PR summarisation | `summarize-pull-request` | Skill |
| 4 | Security scan summary | `summarize-security-findings` | Skill |
| 5 | Onboarding checklist | `generate-onboarding-checklist` | **CLAUDE.md** |

All five names follow the **verb + noun** convention, where the noun is what the workflow produces: a code review, API docs, a pull request summary, a security findings summary and an onboarding checklist.

### 1. `generate-code-review`

| Field | Value |
|-------|-------|
| **Description** | Reads a pull request's changed files (or a `summarize-pull-request` summary) and produces a structured code review report with findings grouped by severity, each with file, line, issue and suggested fix. |
| **`$ARGUMENTS`** | `<pr-number>` (e.g. `/generate-code-review 482`). Empty input → ask for a PR number. |
| **Output artifact** | `code-review-pr-<n>.md`: Summary → Blocking → Should fix → Nitpicks, using the shared severity scale |
| **Layer** | **Skill** |
| **Justification** | Code review is an on-demand, multi-step task with a fixed output format. As a skill, all eight engineers run the same prompt and get the same depth and structure. The review checklist loads only when a review is requested, not in every session. |

### 2. `generate-api-docs`

| Field | Value |
|-------|-------|
| **Description** | Reads a source file or directory, finds its public API endpoints and functions, and generates Markdown API reference docs using the team's endpoint template (signature, parameters, responses, errors, example). |
| **`$ARGUMENTS`** | `<source-path>`: a file or directory (e.g. `/generate-api-docs src/orders/`). Empty input → ask for a path. |
| **Output artifact** | `docs/api/<module>.md`, one file per module, in a fixed template |
| **Layer** | **Skill** |
| **Justification** | Docs are generated on demand when code changes, and the main problem is inconsistent format. A skill with a bundled template forces one format for everyone. The template is only needed while generating docs, so it should not sit in CLAUDE.md. |

### 3. `summarize-pull-request`

| Field | Value |
|-------|-------|
| **Description** | Reads a pull request's diff and metadata and produces a structured PR summary covering intent, changed files grouped by area, risk hotspots, test coverage changes and reviewer focus points, so reviewers do not need to re-read the whole diff. |
| **`$ARGUMENTS`** | `<pr-number>` (e.g. `/summarize-pull-request 482`). Empty input → ask for a PR number. |
| **Output artifact** | `.claude/pipeline/pr-<n>-summary.md`, a fixed-schema summary that is also stage 1 of the composition pipeline in Section 2 |
| **Layer** | **Skill** |
| **Justification** | Summaries are produced on demand per PR, and the problem is the lack of a standard format. A skill gives a fixed schema. That schema also makes the output machine-readable, so another skill can consume it (see Section 2). |

### 4. `summarize-security-findings`

| Field | Value |
|-------|-------|
| **Description** | Reads static analysis output (SARIF or JSON from tools such as Semgrep or CodeQL) and produces a security findings summary that removes duplicates, ranks findings by severity, maps each to its CWE, and gives an owner and remediation for each. |
| **`$ARGUMENTS`** | `<path-to-scan-output>` (e.g. `/summarize-security-findings reports/semgrep.sarif`). Empty input → ask for the scan file. A non-SARIF/JSON file → stop and say so. |
| **Output artifact** | `reports/security/security-summary-<YYYY-MM-DD>.md`, with Critical/High/Medium/Low tables and a remediation list |
| **Layer** | **Skill** |
| **Justification** | It runs on demand after each scan and turns one input into one artifact, which is a clear fit for a skill. Its severity mapping and parsing script are bundled with the skill, so they load only when the security team runs it. |

### 5. `generate-onboarding-checklist`

| Field | Value |
|-------|-------|
| **Description** | The team's onboarding checklist (access requests, local setup, test and deploy commands, first-week tasks, who to ask), kept as the single source of truth in the project's CLAUDE.md. |
| **`$ARGUMENTS`** | None. It is not a slash command. A new joiner asks in any session, e.g. *"what's left on my onboarding checklist?"* or *"how do I run the tests locally?"* |
| **Output artifact** | An `## Onboarding` section in the repo-root `CLAUDE.md`, imported from `docs/onboarding.md` with `@docs/onboarding.md` |
| **Layer** | **CLAUDE.md** (not a skill, not memory) |
| **Justification** | New joiners need this knowledge **all the time**, not just when a command is invoked. Questions like "how do I run the tests?" come up mid-task in any conversation, and CLAUDE.md is loaded in every session, so Claude can always answer. Because it is committed to the repo, it is reviewed in PRs and updated alongside the code, which fixes the outdated Slack message. **Not a skill:** it would only load when invoked, so Claude would not know the setup steps during normal work. **Not memory:** memory is per-developer and not shared, so each person's copy would drift, which is the same problem as Slack. |

### What Goes in Memory?

None of the five workflows. All five are **team** concerns that need one shared, consistent result, and memory is personal. Memory stays for individual preferences that sit on top of the shared skills, for example *"Always show code review findings for files I own first."*

---

## Section 2 — Composition Design

### The Pipeline: `summarize-pull-request` → `generate-code-review`

```
/summarize-pull-request 482                /generate-code-review 482
┌────────────────────────┐   pr-482-summary.md   ┌────────────────────────┐
│ Reads: full diff       │ ───────────────────▶  │ Reads: summary +       │
│ + PR metadata          │  (compact, fixed      │ only hotspot files     │
│ Writes: summary        │   schema)             │ Writes: review report  │
└────────────────────────┘                       └────────────────────────┘
        Stage 1                                          Stage 2
```

### Why These Two

`summarize-pull-request` produces exactly the structured intermediate result that `generate-code-review` needs as input:

| Summary field (stage 1 output) | How the review (stage 2) uses it |
|--------------------------------|----------------------------------|
| Intent of the change | Judges whether the code does what the PR claims |
| Changed files grouped by area | Sets the review order and section headings |
| **Risk hotspots** (files and line ranges) | Decides which files to read in full; the rest are skimmed via the summary |
| Test coverage changes | Flags untested logic without re-deriving it from the diff |

The other workflows do not chain this way. API docs, security scans and onboarding each take a different source input and produce an end artifact.

### Composition Pattern

**Sequential pipeline with a file handoff.**

1. `summarize-pull-request` writes its output to a fixed path: `.claude/pipeline/pr-<n>-summary.md`.
2. `generate-code-review <n>` first checks for that file.
   - **If it exists:** it reads the summary, then reads **only** the risk-hotspot files in full.
   - **If not:** it falls back to reading the diff directly, so the skill still works on its own.
3. Each skill keeps a single responsibility: one summarizes, the other reviews. Neither calls the other, so either can be run, tested or changed independently.

The summary schema lives in `_shared/templates/pr-summary-schema.md`. Both skills reference it, which makes it the contract between the two stages.

### Token-Cost and Context-Window Benefit

The context window holds everything Claude has read in one invocation. If one skill did both jobs, a single context would hold the **full diff**, the **summarization instructions**, the **review checklist** and the **growing review report** at the same time.

Splitting the work bounds each invocation:

| | Single combined skill | Pipeline (2 skills) |
|---|---|---|
| Stage 1 context | — | Full diff + summary instructions |
| Stage 2 context | — | **Compact summary** + hotspot files only + review checklist |
| Peak context | Full diff + both instruction sets + report | Whichever stage is larger, which is much smaller |
| Re-run the review only | Re-reads and re-summarizes the whole diff | Reuses the saved summary; stage 1 is not repeated |

*Illustration:* a 40-file PR might be about 40k tokens of diff. Its summary is about 2k tokens. Stage 2 reads that summary plus perhaps 5 hotspot files, so it never holds the full 40k-token diff **and** the review work at once.

This gives three practical benefits:

- **Lower cost per review**, because the large diff is processed once and reruns of stage 2 are cheap.
- **Better quality**, because the reviewer's context is not crowded with unchanged or low-risk files, so attention goes to the hotspots.
- **No context overflow on large PRs**, because each step stays within its own budget.

The summary is also useful to **human** reviewers, which is the original PR summarisation goal.

---

## Section 3 — Folder Structure

```
custom-skills/                                  # Team skill library (committed; synced to .claude/skills/)
├── README.md                                   # Catalogue: each skill, its $ARGUMENTS, owner, and how to install
│
├── _shared/                                    # Shared assets. No SKILL.md, so never loaded as a skill
│   ├── team-conventions.md                     # Output tone, Markdown style, heading levels, date format; read by every skill
│   ├── severity-scale.md                       # One scale (Blocking / Should fix / Nitpick ↔ Critical–Low), used by code review and security
│   ├── validation-checklist.md                 # Checks every skill runs before returning (all sections present, no empty tables, paths valid)
│   └── templates/
│       ├── report-header.md                    # Common header block: title, source, date, generated-by skill
│       └── pr-summary-schema.md                # Contract between summarize-pull-request → generate-code-review
│
├── generate-code-review/
│   ├── SKILL.md                                # Pipeline stage 2: reads summary if present, else the diff
│   └── references/
│       └── review-checklist.md                 # What to check: correctness, error handling, tests, naming, performance
│
├── generate-api-docs/
│   ├── SKILL.md
│   └── templates/
│       └── endpoint-template.md                # Fixed layout: signature, params, responses, errors, example
│
├── summarize-pull-request/
│   └── SKILL.md                                # Pipeline stage 1: writes .claude/pipeline/pr-<n>-summary.md
│
└── summarize-security-findings/
    ├── SKILL.md
    ├── references/
    │   └── cwe-severity-mapping.md             # Scanner rule → CWE → team severity
    └── scripts/
        └── parse_sarif.py                      # Normalizes SARIF/JSON into one finding list before summarizing

# Not a skill: lives in the project repo, loaded every session
<repo-root>/
├── CLAUDE.md                                   # Includes:  ## Onboarding  →  @docs/onboarding.md
└── docs/
    └── onboarding.md                           # Onboarding checklist, the single source of truth (workflow 5)
```

### Notes on the Structure

- **`_shared/` holds four assets used across skills.** Skills reference them by relative path (e.g. `../_shared/severity-scale.md`). The leading underscore sorts the folder first and shows it is not a skill. Because it has no `SKILL.md`, Claude Code never loads it as one.
- **No design system file is needed.** No skill in this library produces HTML; every artifact is Markdown. If a future skill renders HTML (for example, published API docs), `_shared/design-system.css` would be added here.
- **Skill-specific assets stay with their skill** (`references/`, `templates/`, `scripts/`). They load only when that skill runs, so they never add context to other skills or sessions.
- **The onboarding checklist is outside `custom-skills/`**, because its layer is CLAUDE.md, not a skill.
- **Installation:** sync `custom-skills/*` into the project's `.claude/skills/`, keeping `_shared/` alongside it so the relative paths still resolve. Changes go through PR review like any other code, with an owner listed per skill in `README.md`.
