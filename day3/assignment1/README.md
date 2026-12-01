# Assignment 1 — Fix the Flawed Frontmatter

**Track:** Claude Code · Custom Skills  **Level:** Intermediate

## Problem Statement

### Goal

Identify and fix all four violations in the flawed `SKILL.md` frontmatter block, producing a corrected YAML and a numbered fix list.

### Scenario

Below is the frontmatter block from a `SKILL.md` for a skill that reads a pull request's changed files and produces a structured code review report. The frontmatter contains **four violations** of the Agent Skills open standard specification.

```yaml
---
name: PR-Review-Helper
description: A useful skill for doing code reviews.
compatibility: works with claude code
---
```

The spec rules to apply are those taught in this module:

- the `name` field constraints from the Agent Skills open standard (casing, character set, hyphens, match to folder name)
- the guidance on writing effective `description` fields (input, output, keywords)
- the purpose of the `compatibility` field (specific technical environment requirements only)

### Your Task

- Corrected `name` uses only lowercase letters, numbers, and hyphens — no uppercase characters
- Corrected name communicates what the skill *produces*, not what it *is* — naming convention from the open standard
- Corrected `description` explicitly names the input (PR changed files), the output (structured code review), and includes at least two searchable keywords
- The `compatibility` field is either removed or replaced with a genuine technical environment requirement — not a vague claim
- The fix list contains exactly four items, each citing the original text, the correction, and the spec rule violated
- The corrected `name` value is stated as the folder name that would contain this skill

### What to Submit

Two deliverables saved as `frontmatter-fixes.md`: the corrected frontmatter YAML block, followed by a numbered list of four items — each stating the original text, the correction made, and the spec rule violated.

### Hints

- **The compatibility field:** The spec says it "should only be included if your skill has specific environment requirements." A vague claim like "works with claude code" is not a technical requirement. Most skills don't need this field at all.
- **Writing an effective description:** A good description answers three questions: What goes *in*? What comes *out*? When should a routing agent use this skill? Include concrete keywords — "pull request", "code review", "PR diff" — that an agent can match against a user's request.
- **The name field has two separate violations:** One is a character/casing rule from the spec. The other is a design principle about what a skill name should communicate. They require separate fixes and separate explanations.

---

## Solution

### Submission Structure

```
assignment1/
├── README.md
└── frontmatter-fixes.md    # Corrected YAML + numbered fix list
```

### Summary of Fixes

| # | Field | Original | Fixed | Rule |
|---|-------|----------|-------|------|
| 1 | `name` | `PR-Review-Helper` | `pr-review-report` | Lowercase letters, numbers and hyphens only |
| 2 | `name` | "Helper" (what it *is*) | "report" (what it *produces*) | Name says what the skill produces |
| 3 | `description` | `A useful skill for doing code reviews.` | Names the input, output, trigger and keywords | Description says what the skill does and when to use it |
| 4 | `compatibility` | `works with claude code` | Removed | Only for specific environment requirements |

See [`frontmatter-fixes.md`](frontmatter-fixes.md) for the full corrected YAML and fix list.

### Requirements Checklist

- [x] Corrected `name` uses only lowercase letters, numbers and hyphens
- [x] Corrected name says what the skill *produces*, not what it *is*
- [x] Corrected `description` names the input (PR changed files), the output (structured code review) and has at least two searchable keywords
- [x] `compatibility` removed, since there is no genuine environment requirement
- [x] Fix list has exactly four items, each with the original text, the correction and the spec rule violated
- [x] Corrected `name` is stated as the containing folder name (`pr-review-report/`)
