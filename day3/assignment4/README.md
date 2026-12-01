# Assignment 4 — Design a Team Skill Library

**Track:** Claude Code · Custom Skills  **Level:** Advanced

## Problem Statement

### Goal

Design a complete skill library proposal for a team of eight engineers, covering five manual workflows with skill definitions, a composition design, and a folder structure.

### Scenario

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

### Your Task

- All five workflows are covered in the skill inventory with correct name, description, `$ARGUMENTS`, output artifact, and layer justification
- At least one workflow is correctly assigned to CLAUDE.md or memory rather than a skill, with a valid justification
- The composition design identifies two skills that can form a sequential pipeline and correctly explains the context-window benefit
- Folder structure includes a `_shared/` directory with at least two shared assets identified
- All five skill names follow the naming convention: verb + noun, communicating what the skill produces
- The proposal is delivered as a single Markdown file — not as a verbal description or bullet list without structure

### What to Submit

A single Markdown file named `skills-library-proposal.md` containing all three sections: Skill Inventory, Composition Design, and Folder Structure.

### Hints

- **Which workflow belongs in CLAUDE.md?** Ask: "Does this need to be invoked on demand, or should Claude always know it?" The onboarding checklist is an interesting case — it's a document that gets generated, but the checklist *content* (what new joiners must do) might belong in CLAUDE.md so Claude can reference it in any conversation, not just when a skill is invoked.
- **Finding the composable pair:** Look for two workflows where one produces a structured intermediate result that the other can consume as input. For example, a PR summarisation skill could feed into a release notes skill — the summary is a compact input for the release notes generator, keeping each invocation bounded.
- **Shared assets to include:** At minimum: a design system file (if any skills produce HTML output) and a validation checklist template. You might also add a team-conventions reference file that all skills can read to enforce consistent output tone and format across the library.

---

## Solution

See [`skills-library-proposal.md`](skills-library-proposal.md).

| Workflow | Name | Layer |
|----------|------|-------|
| Code review | `generate-code-review` | Skill |
| API documentation | `generate-api-docs` | Skill |
| PR summarisation | `summarize-pull-request` | Skill |
| Security scan summary | `summarize-security-findings` | Skill |
| Onboarding checklist | `generate-onboarding-checklist` | **CLAUDE.md** |

**Pipeline:** `summarize-pull-request` → `generate-code-review`

### Requirements Checklist

- [x] All five workflows covered with name, description, `$ARGUMENTS`, output artifact and layer justification
- [x] Onboarding checklist assigned to CLAUDE.md, with reasons it is not a skill or memory
- [x] Sequential pipeline identified, with the context-window and token-cost benefit explained
- [x] `custom-skills/_shared/` contains four shared assets
- [x] All five names are verb + noun and say what they produce
- [x] Delivered as a single structured Markdown file
