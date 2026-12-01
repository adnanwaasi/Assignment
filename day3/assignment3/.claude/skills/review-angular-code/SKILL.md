---
name: review-angular-code
description: Reads an Angular file path (component, directive, service or template) and produces a structured style guide violation report. Each violation gives the Angular style guide rule broken, the offending code and a concrete suggested fix. Use when the user asks to review, lint or check Angular code against the Angular style guide, or before a code review of new Angular components and services. Reports only; never edits files.
argument-hint: <path/to/file.ts | file.html>
allowed-tools: Read, Glob
---

# Review Angular Code

Check one Angular file against the team's Angular style guide rules and report every violation.

## Style Guide Reference

All rules come from **one** source: [`references/angular-standards.md`](references/angular-standards.md), which is in this skill's folder.

- Always read `references/angular-standards.md` **before** reviewing any code.
- Only report violations of rules that are listed in that file. Cite each rule by the **ID and name** it has there (for example `DI-01: Prefer inject() over constructor injection`).
- Do not fetch the Angular website, and do not use rules from memory or other sources. If something looks wrong but no rule in the file covers it, leave it out of the report.

## Input: `$ARGUMENTS`

`$ARGUMENTS` is the path to the Angular file to review.

File to review: `$ARGUMENTS`

**Empty-input guard.** Check the arguments before doing anything else:

1. **If `$ARGUMENTS` is empty or only whitespace:** do not proceed. Ask:
   > Which Angular file should I review? Please give a file path, e.g. `/review-angular-code src/app/user-profile/user-profile.ts`

   Wait for the user to reply with a path. Do not guess a file, and do not search the project for one.
2. **If the file does not exist:** stop and reply with the path that was not found.
3. **If the file is not a `.ts` or `.html` file:** stop and reply that this skill reviews Angular TypeScript and template files only.

Continue to the steps only when all three checks pass.

## Steps

1. **Load the rules.** Read `references/angular-standards.md` in full.

2. **Read the target file.** Read `$ARGUMENTS`, keeping track of line numbers.
   - If it is a component with `templateUrl`, also read that template file so that template rules (`CMP-04`, `CMP-07`) can be checked. Report each template violation against the template's own path and line numbers.
   - Read the template only. Do not open other files.

3. **Check every applicable rule.** Go through `references/angular-standards.md` section by section. Each rule's **Applies to** line says which files it covers. Skip rules that do not apply to this file type, and check every rule that does.

4. **Write the report.** Use the exact structure below. Number violations in order of line number. For **each** violation, give the parts in this order: **violation → Angular style guide rule → offending code → suggested fix**.

## Report Structure

````markdown
# Angular Style Review: `<file path>`

**Reference:** `references/angular-standards.md`
**Result:** <N> violation(s) found

## 1. <One-line description of the violation>

**Rule:** <Rule ID>: <Rule name> (<Section>)

**Offending code:** `<file>:<start line>-<end line>`
```ts
<the exact lines from the file, unchanged>
```

**Suggested fix:**
```ts
<the corrected version of the same lines, ready to paste>
```
<One sentence on why the fix satisfies the rule.>

## 2. ...
````

Requirements for every violation:

- **Rule:** use the exact ID and name from `references/angular-standards.md`, never a generic label like "naming issue".
- **Offending code:** copy the exact lines with line numbers. Do not paraphrase.
- **Suggested fix:** give concrete corrected code, not advice like "consider refactoring". For file-name rules (`NAM-*`), the fix is the corrected file name.

If no violations are found, the report is:

```markdown
# Angular Style Review: `<file path>`

**Reference:** `references/angular-standards.md`
**Result:** No violations found.
```

## Scope (Single Responsibility)

This skill **reviews and reports only**. Claude must not:

- Modify, reformat, rename or rewrite any file, including the file under review. Fixes appear only as suggestions in the report.
- Run `ng lint`, tests, formatters or any other command
- Review files other than `$ARGUMENTS` and its linked template
- Create report files. The report is returned in the chat.
