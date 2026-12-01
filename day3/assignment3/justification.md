# Justification — Style Guide Reference Approach

**Chosen approach: Option B — local `references/angular-standards.md` file**

A local reference file works offline and behind corporate proxies. It is curated to the rules our team actually enforces, each with a stable ID that reports can cite, and it loads only when the skill is invoked rather than at session start. Its genuine limitation is that it is a snapshot: when Angular updates its official style guide, the file goes out of date until someone manually re-syncs it, so the reviewer can miss new rules or enforce removed ones.

## Headings-Only Structure of `references/angular-standards.md`

```markdown
# Angular Standards

## 1. Naming
### NAM-01: Separate words in file names with hyphens
### NAM-02: Use the same name for a file's tests with `.spec`
### NAM-03: Match file names to the TypeScript identifier within
### NAM-04: Use the same file name for a component's TypeScript, template, and styles

## 2. Project Structure
### STR-01: One concept per file
### STR-02: Organize by feature, not by type

## 3. Dependency Injection
### DI-01: Prefer `inject()` over constructor injection

## 4. Components and Directives
### CMP-01: Use the application prefix in selectors
### CMP-02: Group Angular-specific properties before methods
### CMP-03: Keep components and directives focused on presentation
### CMP-04: Avoid overly complex logic in templates
### CMP-05: Use `protected` on class members only used by the template
### CMP-06: Use `readonly` for properties that should not change
### CMP-07: Prefer `class` and `style` bindings over `ngClass` and `ngStyle`
### CMP-08: Name event handlers for what they do, not for the triggering event
### CMP-09: Keep lifecycle methods simple
### CMP-10: Use lifecycle hook interfaces
```

The full file is in [`.claude/skills/review-angular-code/references/angular-standards.md`](.claude/skills/review-angular-code/references/angular-standards.md).
