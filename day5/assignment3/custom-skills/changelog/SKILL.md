---
name: changelog
description: Generate Markdown release notes from a list of commit messages, grouped into Features, Fixes and Chores with one plain-English sentence per commit and a dated header. Use when the user runs /changelog, or asks for release notes or a changelog.
argument-hint: "[commit messages, one per line]  (leave empty to use commits since the last git tag)"
allowed-tools: Bash(git log:*), Bash(git describe:*), Bash(git tag --list:*)
---

# /changelog: release notes from commit messages

Turn commit messages into release notes a non-developer can read.

## 1. Get the commit messages

Use the **first** source that has content:

1. **`$ARGUMENTS`**: the text after `/changelog`. Treat each non-empty line as one commit.
2. **Pasted or piped text**: if the user pasted commit messages in the conversation, or they arrived on stdin (`git log --oneline | claude -p "/changelog"`), use those.
3. **Git**: if neither has content, get the commits since the last tag:
   - `git describe --tags --abbrev=0` gives the last tag. If there is no tag, use the last 30 commits.
   - `git log <tag>..HEAD --no-merges --pretty=format:%s` (or `git log -30 --no-merges --pretty=format:%s`)

If all three are empty, reply `No commits found. Pass messages after /changelog, or run inside a git repo.` and stop.

Clean each line before using it:
- Strip a leading short hash (`a1b2c3d `) and leading `- ` or `* `.
- Skip merge commits (`Merge branch …`, `Merge pull request …`) and release commits (`chore(release): …`, `vX.Y.Z`).
- If two lines say the same thing, keep one.

## 2. Put each commit in a category

Use the Conventional Commit prefix (the part before `:`, ignoring any `(scope)` and `!`):

| Prefix | Category |
|--------|----------|
| `feat` | **Features** |
| `fix`, `perf`, `revert` | **Fixes** |
| `chore`, `docs`, `refactor`, `test`, `build`, `ci`, `style` | **Chores** |

No prefix? Decide from the wording. "add", "support", "allow" or "new" means Features. "fix", "correct", "prevent", "handle" or "crash" means Fixes. Anything else is Chores.

A commit with `!` after the type, or `BREAKING CHANGE` in the message, keeps its category **and** is also listed under **⚠️ Breaking Changes** at the top.

## 3. Write one sentence per commit

- One sentence, plain English, past tense, ending with a full stop.
- Say what changed for the **user or developer**, not how. ("Users can now reset their password by email." not "Added resetPassword handler.")
- Expand jargon and abbreviations. Drop the prefix, the scope and ticket noise. Keep a ticket or PR number in brackets at the end if one exists, e.g. `(#142)`.
- Never invent details that aren't in the commit message.

## 4. Output format

Output **only** this Markdown. Use today's date as `YYYY-MM-DD`. Use the version only if the user gave one; otherwise use `Unreleased`.

```markdown
## [Unreleased] - YYYY-MM-DD

### ⚠️ Breaking Changes
- …

### Features
- …

### Fixes
- …

### Chores
- …
```

- Leave out any section that has no entries, including Breaking Changes.
- Keep the original commit order within each section.
- End with one line: `_N commits: X features, Y fixes, Z chores._`

## Example

Input:
```
feat(auth): add password reset via email (#142)
fix: cart total ignored discount codes
chore(deps): bump vitest to 2.1
```

Output:
```markdown
## [Unreleased] - 2026-12-02

### Features
- Users can now reset their password through a link sent by email (#142).

### Fixes
- The cart total now applies discount codes correctly.

### Chores
- Upgraded the Vitest test runner to version 2.1.

_3 commits: 1 feature, 1 fix, 1 chore._
```
