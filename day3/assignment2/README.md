# Assignment 2 — Write the `/generate-unit-tests` Skill

**Track:** Claude Code · Custom Skills  **Level:** Intermediate

## Problem Statement

### Goal

Write a complete `SKILL.md` for `/generate-unit-tests` that reads a Python source file path from `$ARGUMENTS` and generates GWT-structured unit tests for each public function.

### Scenario

Write a complete `SKILL.md` file for a custom skill called `/generate-unit-tests`. This skill reads a source file path from `$ARGUMENTS`, reads the source file, identifies all public functions or methods, and generates a test file following the given/when/then (GWT) structure for each function.

The skill must target Python source files. For each public function, the generated test should include: one happy-path test, one edge-case test (e.g. empty input, None, zero), and one test for expected failure behaviour if applicable. The output is a `.py` test file saved alongside the source file with a `test_` prefix.

You do not need to build or test the skill — the deliverable is the `SKILL.md` file only.

### Your Task

- `SKILL.md` contains all six components in the correct Markdown structure
- The frontmatter description names the input (Python source file path), the output (test file with GWT structure), and the scope (public functions only)
- The `$ARGUMENTS` section includes a guard for empty input
- Step instructions specify: read the file, identify public functions, generate three tests per function (happy path, edge case, failure), save output
- Output path formula produces `test_[source-filename].py` in the same directory as the source file
- The skill follows the single-responsibility principle — it generates unit tests only, no other actions

### What to Submit

A single `SKILL.md` file placed at `.claude/skills/generate-unit-tests/SKILL.md`, covering all six components: frontmatter, `$ARGUMENTS` handling with empty-input guard, step instructions, replacement table, locked-sections note, and output path formula.

### Hints

- **Writing the frontmatter description:** The description is used by routing skills to match this skill to requests. It should answer: "What does this skill take as input?" and "What does it produce?" — e.g. "Reads a Python source file path and generates a `test_*.py` file containing GWT-structured unit tests for each public function."
- **Replacement table for non-HTML output:** For a Python file output, the replacement table lists the sections Claude fills in rather than HTML content zones. For example: test class name, import statement, test functions. The principle is the same — define what Claude writes and what stays fixed.
- **GWT structure reminder:** Given/When/Then: Given (set up the preconditions and inputs), When (call the function under test), Then (assert the expected result). Your instructions should tell Claude to follow this structure for each test, using clear docstrings or comments to label each part.

---

## Solution

### Submission Structure

```
assignment2/
├── README.md
└── .claude/
    └── skills/
        └── generate-unit-tests/
            └── SKILL.md      # → .claude/skills/generate-unit-tests/SKILL.md
```

### The Six Components

| # | Component | Where in `SKILL.md` |
|---|-----------|---------------------|
| 1 | Frontmatter | `name`, `description`, `argument-hint`, `allowed-tools` |
| 2 | `$ARGUMENTS` handling + empty-input guard | **Input: `$ARGUMENTS`** section |
| 3 | Step instructions | **Steps**: read file → identify public functions → generate 3 tests each → save |
| 4 | Replacement table | **Replacement Table**: the placeholders Claude fills in the Python template |
| 5 | Locked-sections note | **Locked Sections**: the parts of the template Claude must not change |
| 6 | Output path formula | **Output Path Formula**: `dirname($ARGUMENTS)/test_<basename>` |

### Design Decisions

- **The description covers input, output and scope.** It says the skill takes a Python source file path, produces a `test_[source-filename].py` file with GWT pytest tests, and covers public functions only. It also includes keywords such as *unit tests*, *pytest* and *Python* so requests can be matched to it.
- **Guards fail fast.** An empty argument stops the skill with a usage message rather than letting Claude guess a file. A non-`.py` path, a missing file or a file that is already a test file also stops it.
- **`allowed-tools: Read, Write`.** The skill only needs to read one file and write one file. Limiting it to these tools enforces single responsibility, because it cannot run shell commands, install packages or edit other files.
- **No `compatibility` field.** The skill has no special environment requirements of its own.
- **Failure tests are written only where the code can fail.** If a function has no failure behaviour, Claude writes a comment saying so instead of inventing a failure.

### Requirements Checklist

- [x] `SKILL.md` contains all six components in the correct Markdown structure
- [x] Frontmatter description names the input (Python source file path), the output (test file with GWT structure) and the scope (public functions only)
- [x] `$ARGUMENTS` section includes a guard for empty input
- [x] Steps cover: read the file, identify public functions, generate three tests per function (happy path, edge case, failure), save the output
- [x] Output path formula produces `test_[source-filename].py` in the same directory as the source file
- [x] The skill generates unit tests only, with no other actions
