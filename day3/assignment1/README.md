# Assignment 1 — Fix the Flawed Frontmatter

**Track:** Claude Code · Custom Skills  **Level:** Intermediate

Problem statement: see [Day 3 README](../README.md#assignment-1).

## Submission Structure

```
assignment1/
├── README.md
└── frontmatter-fixes.md    # Corrected YAML + numbered fix list
```

## Summary of Fixes

| # | Field | Original | Fixed | Rule |
|---|-------|----------|-------|------|
| 1 | `name` | `PR-Review-Helper` | `pr-review-report` | Lowercase letters, numbers and hyphens only |
| 2 | `name` | "Helper" (what it *is*) | "report" (what it *produces*) | Name says what the skill produces |
| 3 | `description` | `A useful skill for doing code reviews.` | Names the input, output, trigger and keywords | Description says what the skill does and when to use it |
| 4 | `compatibility` | `works with claude code` | Removed | Only for specific environment requirements |

See [`frontmatter-fixes.md`](frontmatter-fixes.md) for the full corrected YAML and fix list.

## Requirements Checklist

- [x] Corrected `name` uses only lowercase letters, numbers and hyphens
- [x] Corrected name says what the skill *produces*, not what it *is*
- [x] Corrected `description` names the input (PR changed files), the output (structured code review) and has at least two searchable keywords
- [x] `compatibility` removed, since there is no genuine environment requirement
- [x] Fix list has exactly four items, each with the original text, the correction and the spec rule violated
- [x] Corrected `name` is stated as the containing folder name (`pr-review-report/`)
