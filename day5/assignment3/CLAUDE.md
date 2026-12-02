# Project: Web App (TypeScript)

Five-person team. New here? Do [`SETUP.md`](SETUP.md) first.

## Commands

| Task | Command |
|------|---------|
| Install | `npm ci` |
| Dev server (http://localhost:3000) | `npm run dev` |
| Unit tests (Vitest) | `npm test` |
| One test file | `npm test -- src/path/file.test.ts` |
| Browser tests (Playwright) | `npm run test:e2e` |
| Lint / types | `npm run lint` · `npm run typecheck` |
| Format | `npm run format` |
| Apply DB migrations (local only) | `npm run db:migrate` |

## Layout

- `src/` app code · `src/db/` queries · `db/migrations/` SQL migrations
- `tests/e2e/` Playwright specs · unit tests sit next to the file as `*.test.ts`
- `infra/`, `deploy/`, `.github/workflows/`: **off-limits.** Don't read for changes, don't edit. Ask a human.

## Rules for code changes

- TypeScript `strict` is on. Don't use `any` or `@ts-ignore`. Use `unknown` plus a type guard.
- Run `npm run typecheck && npm test` before saying a change is done. Report failures, don't hide them.
- Every bug fix gets a test that fails without the fix.
- Database: use parameterised queries from `src/db/` only. Never build SQL with string concatenation.
- Schema changes are a new file in `db/migrations/` (`YYYYMMDDHHMM_description.sql`). Never edit an existing migration.
- Never read, print or create `.env*` files. Config comes from environment variables (names in `.env.example`).
- Don't add a dependency without asking first.
- Commit messages: Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`). One logical change per commit.

## Code reviews

When asked to review a diff or PR, check in this order and report under these headings:
1. **Bugs**: logic errors, unhandled `null`/`undefined`, missing `await`.
2. **Security**: SQL built from strings, secrets in code, unvalidated user input.
3. **Tests**: is the change covered? Name the missing test case.
4. **Nits**: naming and readability, at most 5.

Give file and line for each item. Say "none" for an empty heading.

## MCP Setup

| Server | Use it for | Scope | Credentials |
|--------|-----------|-------|-------------|
| `playwright` | Open the running app, click through flows, check UI changes | Project (`.claude/settings.json` + `.mcp.json`) | None |
| `database` | Read-only questions about the **local** dev database | User (`~/.claude/settings.json`) | `DATABASE_URL` env var |

- Start `npm run dev` before using `playwright`. Base URL: `$PLAYWRIGHT_BASE_URL` (default `http://localhost:3000`).
- Use `database` for `SELECT` only. Schema changes go through migrations.
- If a server isn't listed in `/mcp`, tell the developer to check `SETUP.md` step 4. Don't work around it.

## Custom Skills

| Skill | Run | Does |
|-------|-----|------|
| `changelog` | `/changelog` + commit messages, or `/changelog` alone for commits since the last tag | Writes dated Markdown release notes grouped into Features, Fixes and Chores |

Source: `custom-skills/changelog/SKILL.md`. It's linked into `.claude/skills/` so the whole team gets it.

## Hooks (already configured, don't disable)

- **PreToolUse:** blocks Bash commands containing `rm -rf` or `DROP`.
- **PostToolUse:** runs Prettier on files Claude writes or edits.
- **Stop:** desktop notification when Claude finishes.
