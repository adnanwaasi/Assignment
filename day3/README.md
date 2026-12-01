# Day 3 Assignments — Claude Code · Custom Skills

| # | Assignment | Level | Solution |
|---|------------|-------|----------|
| 1 | [Fix the Flawed Frontmatter](#assignment-1) | Intermediate | [`assignment1/`](assignment1/) |
| 2 | [Write the `/generate-unit-tests` Skill](#assignment-2) | Intermediate | [`assignment2/`](assignment2/) |
| 3 | [Write the `/review-angular-code` Skill](#assignment-3) | Intermediate | [`assignment3/`](assignment3/) |
| 4 | [Design a Team Skill Library](#assignment-4) | Advanced | [`assignment4/`](assignment4/) |

---

## Assignment 1

### Fix the Flawed Frontmatter

**Level:** Intermediate  **Solution:** [`assignment1/`](assignment1/)

#### Goal

Identify and fix all four violations in the flawed `SKILL.md` frontmatter block, producing a corrected YAML and a numbered fix list.

#### Scenario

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

#### Your Task

- Corrected `name` uses only lowercase letters, numbers, and hyphens — no uppercase characters
- Corrected name communicates what the skill *produces*, not what it *is* — naming convention from the open standard
- Corrected `description` explicitly names the input (PR changed files), the output (structured code review), and includes at least two searchable keywords
- The `compatibility` field is either removed or replaced with a genuine technical environment requirement — not a vague claim
- The fix list contains exactly four items, each citing the original text, the correction, and the spec rule violated
- The corrected `name` value is stated as the folder name that would contain this skill

#### What to Submit

Two deliverables saved as `frontmatter-fixes.md`: the corrected frontmatter YAML block, followed by a numbered list of four items — each stating the original text, the correction made, and the spec rule violated.

#### Hints

- **The compatibility field:** The spec says it "should only be included if your skill has specific environment requirements." A vague claim like "works with claude code" is not a technical requirement. Most skills don't need this field at all.
- **Writing an effective description:** A good description answers three questions: What goes *in*? What comes *out*? When should a routing agent use this skill? Include concrete keywords — "pull request", "code review", "PR diff" — that an agent can match against a user's request.
- **The name field has two separate violations:** One is a character/casing rule from the spec. The other is a design principle about what a skill name should communicate. They require separate fixes and separate explanations.

---

## Assignment 2

### Write the `/generate-unit-tests` Skill

**Level:** Intermediate  **Solution:** [`assignment2/`](assignment2/)

#### Goal

Write a complete `SKILL.md` for `/generate-unit-tests` that reads a Python source file path from `$ARGUMENTS` and generates GWT-structured unit tests for each public function.

#### Scenario

Write a complete `SKILL.md` file for a custom skill called `/generate-unit-tests`. This skill reads a source file path from `$ARGUMENTS`, reads the source file, identifies all public functions or methods, and generates a test file following the given/when/then (GWT) structure for each function.

The skill must target Python source files. For each public function, the generated test should include: one happy-path test, one edge-case test (e.g. empty input, None, zero), and one test for expected failure behaviour if applicable. The output is a `.py` test file saved alongside the source file with a `test_` prefix.

You do not need to build or test the skill — the deliverable is the `SKILL.md` file only.

#### Your Task

- `SKILL.md` contains all six components in the correct Markdown structure
- The frontmatter description names the input (Python source file path), the output (test file with GWT structure), and the scope (public functions only)
- The `$ARGUMENTS` section includes a guard for empty input
- Step instructions specify: read the file, identify public functions, generate three tests per function (happy path, edge case, failure), save output
- Output path formula produces `test_[source-filename].py` in the same directory as the source file
- The skill follows the single-responsibility principle — it generates unit tests only, no other actions

#### What to Submit

A single `SKILL.md` file placed at `.claude/skills/generate-unit-tests/SKILL.md`, covering all six components: frontmatter, `$ARGUMENTS` handling with empty-input guard, step instructions, replacement table, locked-sections note, and output path formula.

#### Hints

- **Writing the frontmatter description:** The description is used by routing skills to match this skill to requests. It should answer: "What does this skill take as input?" and "What does it produce?" — e.g. "Reads a Python source file path and generates a `test_*.py` file containing GWT-structured unit tests for each public function."
- **Replacement table for non-HTML output:** For a Python file output, the replacement table lists the sections Claude fills in rather than HTML content zones. For example: test class name, import statement, test functions. The principle is the same — define what Claude writes and what stays fixed.
- **GWT structure reminder:** Given/When/Then: Given (set up the preconditions and inputs), When (call the function under test), Then (assert the expected result). Your instructions should tell Claude to follow this structure for each test, using clear docstrings or comments to label each part.

---

## Assignment 3

### Write the `/review-angular-code` Skill

**Level:** Intermediate  **Solution:** [`assignment3/`](assignment3/)

#### Goal

Write a complete `SKILL.md` for `/review-angular-code` that checks Angular files against the style guide and produces a structured violation report, choosing and justifying one of three reference approaches.

#### Scenario

Your team builds Angular applications. Before any code review, you want Claude Code to check new components and services against the official [Angular Style Guide](https://angular.dev/style-guide). Write a complete `SKILL.md` for a skill called `/review-angular-code`.

The skill accepts a file path via `$ARGUMENTS` and produces a structured review report: for each violation found, the report must include the specific Angular style guide rule that was broken, the offending code, and a concrete suggested fix.

**Before writing the SKILL.md, you must make one explicit design decision:** how will the skill reference the Angular Style Guide? Choose one approach and implement it:

- **Option A — URL in instructions:** Reference `https://angular.dev/style-guide` directly in the step instructions. Claude fetches or cites the guide at invocation time.
- **Option B — Local `references/` file:** Create a `references/angular-standards.md` file in the skill folder containing the key Angular conventions, and reference it by path from the SKILL.md instructions.
- **Option C — Passed via `$ARGUMENTS`:** Accept both the file path and the standards reference as structured input, so the skill can be used with any coding standard, not just Angular.

#### Your Task

- Frontmatter `name` is valid per spec and the `description` names the input (Angular file path), output (violation report), and includes keywords ("Angular", "style guide")
- `$ARGUMENTS` handling includes an empty-input guard that asks for a file path before proceeding
- Step instructions specify the exact output structure: violation → Angular style guide rule name → offending code → suggested fix
- The chosen style guide reference approach is clearly and consistently implemented — not mentioned in passing and then ignored
- Skill follows single responsibility: it reviews and reports only — it does not modify, reformat, or rewrite any files
- Justification names a concrete advantage of the chosen approach (e.g. "always reflects the latest Angular rules" or "works offline and is curated to team conventions") and one genuine limitation

#### What to Submit

Two deliverables: (1) `SKILL.md` for the `/review-angular-code` skill; (2) a `justification.md` of 2–3 sentences naming one advantage and one limitation of your chosen approach. If Option B, also include the headings-only structure of `references/angular-standards.md`.

#### Hints

- **The URL approach has a hidden dependency:** Referencing a URL in instructions means the skill's quality depends on network availability and whether Claude can fetch external content at invocation time. What happens in an offline environment or behind a corporate proxy? That's one limitation worth naming.
- **The `references/` directory is designed for exactly this:** The Agent Skills open standard defines an optional `references/` subdirectory for documentation that the skill reads on demand. A local `references/angular-standards.md` is always available, can be curated to only the rules your team enforces, and loads only when the skill is activated — not at session start.
- **What makes a useful violation report:** A report that just says "naming convention violated" is not actionable. Tell Claude to include: (1) the exact line or block with the issue, (2) the Angular style guide rule ID or name (e.g. "Style 02-01: Component selector naming"), and (3) the corrected version — so a developer can act on the report without opening the style guide themselves.

---

## Assignment 4

### Design a Team Skill Library

**Level:** Advanced  **Solution:** [`assignment4/`](assignment4/)

#### Goal

Design a complete skill library proposal for a team of eight engineers, covering five manual workflows with skill definitions, a composition design, and a folder structure.

#### Scenario

You are a senior developer joining a team of eight engineers who currently have no shared skill library. They do the following workflows manually in Claude Code every week, with inconsistent results:

1. **Code review** — each developer writes their own prompt, producing reviews of varying depth and format.
2. **API documentation** — generated manually from source files; different developers produce different formats.
3. **PR summarisation** — no standard format; reviewers often need to re-read the diff.
4. **Security scan summary** — the security team generates reports manually from static analysis output.
5. **Onboarding checklist** — new joiners get a checklist from a Slack message that is outdated.

Your task is to design a skill library proposal covering these five workflows. The proposal is a Markdown document (`skills-library-proposal.md`) containing three sections:

- **Section 1 — Skill Inventory:** For each of the five workflows, specify: the skill name, a one-sentence description, the expected `$ARGUMENTS`, the output artifact, and the appropriate persistence layer (skill, CLAUDE.md, or memory) with a brief justification.
- **Section 2 — Composition Design:** Two of the five workflows can be composed as a pipeline. Identify which two, describe the composition pattern, and explain the token-cost benefit of splitting them.
- **Section 3 — Folder Structure:** Propose the `custom-skills/` directory layout for this library, including shared assets. Show the structure as an annotated directory tree.

#### Your Task

- All five workflows are covered in the skill inventory with correct name, description, `$ARGUMENTS`, output artifact, and layer justification
- At least one workflow is correctly assigned to CLAUDE.md or memory rather than a skill, with a valid justification
- The composition design identifies two skills that can form a sequential pipeline and correctly explains the context-window benefit
- Folder structure includes a `_shared/` directory with at least two shared assets identified
- All five skill names follow the naming convention: verb + noun, communicating what the skill produces
- The proposal is delivered as a single Markdown file — not as a verbal description or bullet list without structure

#### What to Submit

A single Markdown file named `skills-library-proposal.md` containing all three sections: Skill Inventory, Composition Design, and Folder Structure.

#### Hints

- **Which workflow belongs in CLAUDE.md?** Ask: "Does this need to be invoked on demand, or should Claude always know it?" The onboarding checklist is an interesting case — it's a document that gets generated, but the checklist *content* (what new joiners must do) might belong in CLAUDE.md so Claude can reference it in any conversation, not just when a skill is invoked.
- **Finding the composable pair:** Look for two workflows where one produces a structured intermediate result that the other can consume as input. For example, a PR summarisation skill could feed into a release notes skill — the summary is a compact input for the release notes generator, keeping each invocation bounded.
- **Shared assets to include:** At minimum: a design system file (if any skills produce HTML output) and a validation checklist template. You might also add a team-conventions reference file that all skills can read to enforce consistent output tone and format across the library.
