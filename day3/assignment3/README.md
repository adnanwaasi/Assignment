# Assignment 3 — Write the `/review-angular-code` Skill

**Track:** Claude Code · Custom Skills  **Level:** Intermediate

## Problem Statement

### Goal

Write a complete `SKILL.md` for `/review-angular-code` that checks Angular files against the style guide and produces a structured violation report, choosing and justifying one of three reference approaches.

### Scenario

Your team builds Angular applications. Before any code review, you want Claude Code to check new components and services against the official [Angular Style Guide](https://angular.dev/style-guide). Write a complete `SKILL.md` for a skill called `/review-angular-code`.

The skill accepts a file path via `$ARGUMENTS` and produces a structured review report: for each violation found, the report must include the specific Angular style guide rule that was broken, the offending code, and a concrete suggested fix.

**Before writing the SKILL.md, you must make one explicit design decision:** how will the skill reference the Angular Style Guide? Choose one approach and implement it:

- **Option A — URL in instructions:** Reference `https://angular.dev/style-guide` directly in the step instructions. Claude fetches or cites the guide at invocation time.
- **Option B — Local `references/` file:** Create a `references/angular-standards.md` file in the skill folder containing the key Angular conventions, and reference it by path from the SKILL.md instructions.
- **Option C — Passed via `$ARGUMENTS`:** Accept both the file path and the standards reference as structured input, so the skill can be used with any coding standard, not just Angular.

### Your Task

- Frontmatter `name` is valid per spec and the `description` names the input (Angular file path), output (violation report), and includes keywords ("Angular", "style guide")
- `$ARGUMENTS` handling includes an empty-input guard that asks for a file path before proceeding
- Step instructions specify the exact output structure: violation → Angular style guide rule name → offending code → suggested fix
- The chosen style guide reference approach is clearly and consistently implemented — not mentioned in passing and then ignored
- Skill follows single responsibility: it reviews and reports only — it does not modify, reformat, or rewrite any files
- Justification names a concrete advantage of the chosen approach (e.g. "always reflects the latest Angular rules" or "works offline and is curated to team conventions") and one genuine limitation

### What to Submit

Two deliverables: (1) `SKILL.md` for the `/review-angular-code` skill; (2) a `justification.md` of 2–3 sentences naming one advantage and one limitation of your chosen approach. If Option B, also include the headings-only structure of `references/angular-standards.md`.

### Hints

- **The URL approach has a hidden dependency:** Referencing a URL in instructions means the skill's quality depends on network availability and whether Claude can fetch external content at invocation time. What happens in an offline environment or behind a corporate proxy? That's one limitation worth naming.
- **The `references/` directory is designed for exactly this:** The Agent Skills open standard defines an optional `references/` subdirectory for documentation that the skill reads on demand. A local `references/angular-standards.md` is always available, can be curated to only the rules your team enforces, and loads only when the skill is activated — not at session start.
- **What makes a useful violation report:** A report that just says "naming convention violated" is not actionable. Tell Claude to include: (1) the exact line or block with the issue, (2) the Angular style guide rule ID or name (e.g. "Style 02-01: Component selector naming"), and (3) the corrected version — so a developer can act on the report without opening the style guide themselves.

---

## Solution

### Design Decision

**Option B: local `references/angular-standards.md`.** See [`justification.md`](justification.md).

| Option | Why not chosen / chosen |
|--------|-------------------------|
| A — URL in instructions | Depends on network access at invocation time; fails offline or behind a proxy |
| **B — Local references file** | **Always available, curated to team rules, stable rule IDs, loaded only on demand** |
| C — Passed via `$ARGUMENTS` | Generic, but every caller must supply the standard, and the skill would no longer be Angular-specific |

### Submission Structure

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

### How Option B Is Used Throughout the Skill

- **Style Guide Reference** section: the references file is the only rule source. No web fetches and no rules from memory.
- **Step 1** loads the file before any code is reviewed.
- **Step 3** checks the rules section by section, using each rule's *Applies to* line.
- **Report structure:** every violation cites the rule ID and name from the file. The report header names the file as its reference.

### Requirements Checklist

- [x] Frontmatter `name` is valid per the spec (`review-angular-code`); `description` names the input (Angular file path) and output (violation report) and includes the keywords "Angular" and "style guide"
- [x] `$ARGUMENTS` handling includes an empty-input guard that asks for a file path before proceeding
- [x] Steps specify the exact output structure: violation → Angular style guide rule → offending code → suggested fix
- [x] The chosen reference approach (Option B) is implemented consistently, not mentioned in passing
- [x] Single responsibility: reviews and reports only (`allowed-tools: Read, Glob`), with no edits, reformatting or rewrites
- [x] Justification names one concrete advantage and one genuine limitation
