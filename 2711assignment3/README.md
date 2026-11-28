# Assignment 3 — Persist Context Across Sessions with Memory Files

**Track:** Claude Code · Session Management  **Level:** Intermediate

## Goal

Create a memory file that persists working-style preferences across Claude Code sessions, so they apply automatically without being restated.

## Submission Structure

```
2711assignment3/
├── README.md
└── memory/
    └── working-style.md    # → ~/.claude/projects/[project-path]/memory/working-style.md
```

> **Note:** The memory file belongs in the user's home directory, not in a repository. It is included here so the submission can be reviewed in one place. Install it at the path below.

## The Memory File

```markdown
---
name: working-style
description: My preferred response style for all sessions
metadata:
  type: user
---

# Working Style

- Always use Python for all code examples.
- Respond in fewer than three sentences.
- Start every answer with a one-line summary.
```

| Preference (descriptive) | Directive in the file |
|--------------------------|-----------------------|
| "I want all code examples in Python" | Always use Python for all code examples. |
| "Responses under three sentences" | Respond in fewer than three sentences. |
| "Always start with a one-line summary" | Start every answer with a one-line summary. |

Each preference is rewritten as an imperative directive, because Claude applies directives reliably while descriptive preferences are interpreted loosely.

## Part A — Experience the Problem

1. Start a fresh Claude Code session in any project.
2. State the preferences: *"I want all code examples in Python, responses under three sentences, and always start your answer with a one-line summary."*
3. Ask: *"What is a decorator?"* — Claude follows the stated preferences.
4. Run `/clear` to start a new session.
5. Ask the same question again — Claude has no memory of the preferences and answers in its default style.

**Why:** Preferences given in conversation live only in that session's context. `/clear` discards the context, so they are lost.

## Part B — Fix It with a Memory File

### 1. Locate the project's memory directory

The memory path is keyed by the project's absolute path. Open `~/.claude/projects/` and find the folder whose name matches the project location (path separators are replaced with `-`):

| OS | Project location | Memory directory |
|----|------------------|------------------|
| macOS | `/Users/me/code/my-app` | `~/.claude/projects/-Users-me-code-my-app/memory/` |
| Linux | `/home/me/code/my-app` | `~/.claude/projects/-home-me-code-my-app/memory/` |
| Windows | `C:\Users\me\code\my-app` | `%USERPROFILE%\.claude\projects\C--Users-me-code-my-app\memory\` |

Create the `memory/` subfolder if it does not exist yet.

### 2. Install the file

macOS / Linux:

```bash
MEMORY_DIR=~/.claude/projects/<your-project-folder>/memory
mkdir -p "$MEMORY_DIR"
cp memory/working-style.md "$MEMORY_DIR/working-style.md"
```

Windows (PowerShell):

```powershell
$MemoryDir = "$env:USERPROFILE\.claude\projects\<your-project-folder>\memory"
New-Item -ItemType Directory -Force -Path $MemoryDir | Out-Null
Copy-Item memory\working-style.md "$MemoryDir\working-style.md"
```

### 3. Verify

1. Run `/clear` to start a fresh session.
2. Ask *"What is a decorator?"* without mentioning any preferences.
3. Check that the very first response follows all three rules.

**Expected shape of the response:**

> A decorator wraps a function to extend its behaviour without changing its code.
>
> It takes a function as input and returns a new function that adds logic before or after the original call.
>
> ```python
> def log_calls(func):
>     def wrapper(*args, **kwargs):
>         print(f"Calling {func.__name__}")
>         return func(*args, **kwargs)
>     return wrapper
>
> @log_calls
> def greet(name):
>     return f"Hello, {name}"
> ```

| Check | Pass condition |
|-------|----------------|
| Python | Code example is written in Python |
| Length | Fewer than three sentences of prose |
| Summary | First line is a one-line summary |

If any check fails, confirm the frontmatter is valid YAML (opening and closing `---`, two-space indent under `metadata`) and that the file sits in the correct project folder.

## Requirements Checklist

- [x] File saved at `~/.claude/projects/[project-path]/memory/working-style.md`
- [x] Valid YAML frontmatter with `name`, `description` and `type: user`
- [x] Body contains all three preferences written as directives ("Always…", "Respond in…", "Start every…")
- [x] A fresh session applies all three preferences without being told
