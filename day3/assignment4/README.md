# Assignment 4 — Design a Team Skill Library

**Track:** Claude Code · Custom Skills  **Level:** Advanced

Problem statement: see [Day 3 README](../README.md#assignment-4).

See [`skills-library-proposal.md`](skills-library-proposal.md).

| Workflow | Name | Layer |
|----------|------|-------|
| Code review | `generate-code-review` | Skill |
| API documentation | `generate-api-docs` | Skill |
| PR summarisation | `summarize-pull-request` | Skill |
| Security scan summary | `summarize-security-findings` | Skill |
| Onboarding checklist | `generate-onboarding-checklist` | **CLAUDE.md** |

**Pipeline:** `summarize-pull-request` → `generate-code-review`

## Requirements Checklist

- [x] All five workflows covered with name, description, `$ARGUMENTS`, output artifact and layer justification
- [x] Onboarding checklist assigned to CLAUDE.md, with reasons it is not a skill or memory
- [x] Sequential pipeline identified, with the context-window and token-cost benefit explained
- [x] `custom-skills/_shared/` contains four shared assets
- [x] All five names are verb + noun and say what they produce
- [x] Delivered as a single structured Markdown file
