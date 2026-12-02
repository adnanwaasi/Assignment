## 1. Suspicious Rows

| Row | id | Column | Value | Issue |
|-----|----|--------|-------|-------|
| 3 | 3 | email | (blank) | Required field is empty |
| 5 | 5 | age | -5 | Outside expected range 0-120 (negative age) |
| 4 | 4 | id | 4 | Duplicate ID, also used by Row 7 (Sneha Iyer) |
| 7 | 4 | id | 4 | Duplicate ID, also used by Row 4 (Karan Singh); id 7 is missing from the sequence |
| 8 | 8 | score | 150 | Outside expected range 0-100 |
| 9 | 9 | email | arjun.desai.example.com | Malformed email, no "@" |

## 2. Data Quality Summary

All 10 data rows were checked across the five required columns (`id`, `name`, `email`, `age`, `score`). Five rows have at least one problem: Rows 3, 5, 7, 8 and 9. Row 4 is clean on its own but is the other half of the duplicate pair with Row 7. There are four kinds of problem: a missing required value (one blank email), a duplicated primary key (id 4 appears twice, and id 7 is absent, so Row 7 was probably meant to be id 7), out-of-range numbers (a negative age and a score above 100), and a malformed email address. The `name` column is complete, and the other values look plausible. Even so, half the export has issues, including a duplicate key that would break any join or upsert on `id`. The export is **not safe to use as-is** until these rows are corrected or excluded.

## 3. Top Anomalies

1. **Row 7 (id 4): duplicate ID.** Karan Singh shares id 4 with Sneha Iyer in Row 4. Lookups, joins and upserts keyed on `id` will be ambiguous or silently overwrite one record. id 7 is missing, so this is most likely a data-entry or export bug. *Fix:* re-assign Row 7 to id 7 (after confirming against the source table) and add a UNIQUE/PRIMARY KEY constraint on `id`.
2. **Row 3 (id 3): blank email.** Rohan Mehta has no email, so any email-based feature (login, notifications, de-duplication) fails for this user. *Fix:* backfill the address from the source system, or mark the record incomplete. Add a NOT NULL constraint on `email`.
3. **Row 5 (id 5): age is -5.** A negative age is impossible. It is likely a sign error or a sentinel value leaking into the export, and it will skew any age statistics. *Fix:* correct it from the source (possibly 5 or 55, so confirm, don't guess) and add a CHECK constraint `age BETWEEN 0 AND 120`.
4. **Row 8 (id 8): score is 150.** This exceeds the 0-100 scale, which distorts averages and rankings. It could be a typo (for example 50 or 100) or a different scale. *Fix:* verify the true score and add a CHECK constraint `score BETWEEN 0 AND 100`.
5. **Row 9 (id 9): malformed email `arjun.desai.example.com`.** It has no "@". The "@" was probably typed as a ".", so messages to this user will bounce. *Fix:* correct it to `arjun.desai@example.com` after confirming with the user, and validate the email format on input.
