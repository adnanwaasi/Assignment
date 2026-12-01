# Angular Standards

Team-curated rules from the official Angular Style Guide (https://angular.dev/style-guide). This is the **only** rule source for `/review-angular-code`. Each rule has a stable ID so that review reports can cite it.

**Last synced with angular.dev/style-guide:** December 2026
**Team selector prefix:** `app`

---

## 1. Naming

### NAM-01: Separate words in file names with hyphens
- **Applies to:** all files
- **Rule:** Use hyphens (kebab-case) to separate words in file names.
- **Example:** `userProfile.ts` → `user-profile.ts`

### NAM-02: Use the same name for a file's tests with `.spec`
- **Applies to:** test files
- **Rule:** Unit test files have the same base name as the file they test, ending in `.spec.ts`.
- **Example:** `user-profile.test.ts` → `user-profile.spec.ts`

### NAM-03: Match file names to the TypeScript identifier within
- **Applies to:** `.ts` files
- **Rule:** Name the file after the main class or function it contains. Avoid generic names such as `helpers.ts`, `utils.ts` or `common.ts`.
- **Example:** class `UserProfile` in `component.ts` → `user-profile.ts`

### NAM-04: Use the same file name for a component's TypeScript, template, and styles
- **Applies to:** components
- **Rule:** `templateUrl` and `styleUrl` point to files with the same base name as the component's `.ts` file.
- **Example:** `user-profile.ts` + `profile-view.html` → `user-profile.ts` + `user-profile.html`

---

## 2. Project Structure

### STR-01: One concept per file
- **Applies to:** `.ts` files
- **Rule:** A file contains one component, directive, service or closely related concept. Split files that declare several unrelated classes.

### STR-02: Organize by feature, not by type
- **Applies to:** all files (check the file path)
- **Rule:** Do not place files in type-based folders such as `components/`, `services/` or `directives/`. Group them by feature instead.
- **Example:** `src/app/components/user-profile.ts` → `src/app/user-profile/user-profile.ts`

---

## 3. Dependency Injection

### DI-01: Prefer `inject()` over constructor injection
- **Applies to:** components, directives, services, pipes
- **Rule:** Use the `inject()` function in a field initializer rather than constructor parameters.
- **Example:** `constructor(private http: HttpClient) {}` → `private readonly http = inject(HttpClient);`

---

## 4. Components and Directives

### CMP-01: Use the application prefix in selectors
- **Applies to:** components, directives
- **Rule:** Component selectors use the team prefix in kebab-case (`app-user-profile`). Directive attribute selectors use the prefix in camelCase (`[appTooltip]`).
- **Example:** `selector: 'user-profile'` → `selector: 'app-user-profile'`

### CMP-02: Group Angular-specific properties before methods
- **Applies to:** components, directives
- **Rule:** Injected dependencies, inputs, outputs and queries are declared at the top of the class, before any methods.

### CMP-03: Keep components and directives focused on presentation
- **Applies to:** components, directives
- **Rule:** Logic not related to the UI (HTTP calls, data transformation, validation rules) belongs in services or plain functions, not in the component class.

### CMP-04: Avoid overly complex logic in templates
- **Applies to:** templates (`.html` or inline `template`)
- **Rule:** Move complex expressions (chained ternaries, long boolean logic, method calls with computation) into the TypeScript class, usually as a `computed()` signal.
- **Example:** `@if (user && user.roles.includes('admin') && !user.suspended)` → `@if (isActiveAdmin())`

### CMP-05: Use `protected` on class members only used by the template
- **Applies to:** components
- **Rule:** Members that are read only by the component's template, not by other classes, are marked `protected`, not `public`.

### CMP-06: Use `readonly` for properties that should not change
- **Applies to:** components, directives
- **Rule:** Mark properties that Angular initializes as `readonly`: `input()`, `model()`, `output()` and signal queries. This does not apply to decorator-based `@Input()` properties.
- **Example:** `name = input<string>();` → `readonly name = input<string>();`

### CMP-07: Prefer `class` and `style` bindings over `ngClass` and `ngStyle`
- **Applies to:** templates
- **Rule:** Use native `[class.x]`, `[class]`, `[style.x]` and `[style]` bindings instead of the `NgClass` and `NgStyle` directives.
- **Example:** `[ngClass]="{ active: isActive }"` → `[class.active]="isActive"`

### CMP-08: Name event handlers for what they do, not for the triggering event
- **Applies to:** components, templates
- **Rule:** Event handler methods describe the action they perform.
- **Example:** `(click)="handleClick()"` → `(click)="saveUserData()"`

### CMP-09: Keep lifecycle methods simple
- **Applies to:** components, directives
- **Rule:** Lifecycle hooks such as `ngOnInit` call well-named methods rather than holding long logic directly.

### CMP-10: Use lifecycle hook interfaces
- **Applies to:** components, directives
- **Rule:** A class that defines a lifecycle hook implements the matching interface (`OnInit`, `OnDestroy`, …).
- **Example:** `export class UserProfile { ngOnInit() {} }` → `export class UserProfile implements OnInit { ngOnInit() {} }`
