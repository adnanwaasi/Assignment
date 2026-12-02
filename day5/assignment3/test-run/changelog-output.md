## [Unreleased] - 2026-12-02

### ⚠️ Breaking Changes
- Requests for an order that doesn't exist now return a 404 error instead of a successful empty response (#151).

### Features
- Users can now reset their password through a link sent by email (#142).
- Users can now switch the app to dark mode from the settings page.

### Fixes
- The cart total now applies discount codes correctly.
- Requests for an order that doesn't exist now return a 404 error instead of a successful empty response (#151).
- Order lists sorted by date load faster thanks to a new database index.
- The app no longer crashes when a user cancels a profile photo upload.

### Chores
- Upgraded the Vitest test runner to version 2.1.
- Documented the `DATABASE_URL` setting in the setup guide.
- Added a browser test for checking out with an expired card.

_9 commits: 2 features, 4 fixes, 3 chores._
