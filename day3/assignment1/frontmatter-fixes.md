# Frontmatter Fixes — `pr-review-report`

## Corrected Frontmatter

Skill folder: `pr-review-report/` → file at `pr-review-report/SKILL.md`

```yaml
---
name: pr-review-report
description: Reads the changed files in a pull request (the PR diff) and produces a structured code review report listing bugs, security risks, style issues and missing tests, grouped by file and severity. Use when the user asks for a code review, a PR review, feedback on a pull request, or a review of a diff before merging.
---
```

The corrected `name` value, `pr-review-report`, is also the name of the folder that contains this skill. The Agent Skills standard requires the two to match.

## Fix List

1. **`name`: uppercase characters**
   - **Original:** `name: PR-Review-Helper`
   - **Correction:** `name: pr-review-report`
   - **Spec rule violated:** The `name` field may contain only lowercase letters (`a-z`), numbers (`0-9`) and hyphens (`-`), and must match the skill's folder name. `PR`, `R` and `H` are uppercase, so the original is invalid. The corrected name is all lowercase, uses single hyphens with none at the start or end, and matches the folder `pr-review-report/`.

2. **`name`: describes what the skill *is*, not what it *produces***
   - **Original:** `PR-Review-Helper` (the word "Helper" describes the skill's role)
   - **Correction:** `pr-review-report` (names the output: a review report for a PR)
   - **Spec rule violated:** The open standard's naming convention says a skill name should say what the skill produces or does. "Helper" is a generic label that could fit almost any skill, so it gives an agent nothing to tell this skill apart from others. "Report" names the actual output.

3. **`description`: vague, with no input, output or keywords**
   - **Original:** `description: A useful skill for doing code reviews.`
   - **Correction:** `description: Reads the changed files in a pull request (the PR diff) and produces a structured code review report listing bugs, security risks, style issues and missing tests, grouped by file and severity. Use when the user asks for a code review, a PR review, feedback on a pull request, or a review of a diff before merging.`
   - **Spec rule violated:** The `description` must say what the skill does and when to use it, because the agent uses it to decide whether to load the skill. The original says nothing about the input or the output and wastes words on "A useful skill". The correction answers three questions. **In:** the PR's changed files. **Out:** a structured code review report. **When:** on a request for a code review. It also includes searchable keywords: *pull request*, *PR diff*, *code review*, *PR review*, *diff*.

4. **`compatibility`: a vague claim instead of an environment requirement**
   - **Original:** `compatibility: works with claude code`
   - **Correction:** Field removed.
   - **Spec rule violated:** `compatibility` is optional and should only be included if the skill has specific environment requirements, such as required system packages, a runtime or network access. "Works with claude code" is a vague claim about the product, not a technical requirement, and this skill only needs to read files, so it has no special requirements. *(If the skill fetched PRs through the GitHub CLI, an acceptable alternative would be `compatibility: Requires git and the GitHub CLI (gh) with network access to fetch pull request diffs.`)*
