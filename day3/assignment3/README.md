# Assignment 3 — Write the `/review-angular-code` Skill

**Track:** Claude Code · Custom Skills  **Level:** Intermediate

## Goal

Write a complete `SKILL.md` for `/review-angular-code`. The skill checks an Angular file against the style guide and produces a structured violation report. The assignment also requires choosing and justifying one of three ways to reference the style guide.

## Design Decision

**Option B: local `references/angular-standards.md`.** See [`justification.md`](justification.md).

| Option | Why not chosen / chosen |
|--------|-------------------------|
| A — URL in instructions | Depends on network access at invocation time; fails offline or behind a proxy |
| **B — Local references file** | **Always available, curated to team rules, stable rule IDs, loaded only on demand** |
| C — Passed via `$ARGUMENTS` | Generic, but every caller must supply the standard, and the skill would no longer be Angular-specific |

## Submission Structure

```
assignment3/
├── README.md
├── justification.md                        # Deliverable 2 (+ headings-only structure)
└── .claude/
    └── skills/
        └── review-angular-code/
            ├── SKILL.md                    # Deliverable 1
            └── references/
                └── angular-standards.md    # Rule source (Option B)
```

## How Option B Is Used Throughout the Skill

- **Style Guide Reference** section: the references file is the only rule source. No web fetches and no rules from memory.
- **Step 1** loads the file before any code is reviewed.
- **Step 3** checks the rules section by section, using each rule's *Applies to* line.
- **Report structure:** every violation cites the rule ID and name from the file. The report header names the file as its reference.

## Requirements Checklist

- [x] Frontmatter `name` is valid per the spec (`review-angular-code`); `description` names the input (Angular file path) and output (violation report) and includes the keywords "Angular" and "style guide"
- [x] `$ARGUMENTS` handling includes an empty-input guard that asks for a file path before proceeding
- [x] Steps specify the exact output structure: violation → Angular style guide rule → offending code → suggested fix
- [x] The chosen reference approach (Option B) is implemented consistently, not mentioned in passing
- [x] Single responsibility: reviews and reports only (`allowed-tools: Read, Glob`), with no edits, reformatting or rewrites
- [x] Justification names one concrete advantage and one genuine limitation
