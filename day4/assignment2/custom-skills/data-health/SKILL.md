---
name: data-health
description: Run a data quality health check on the connected database and produce a report covering null values in required columns, duplicate records, and calculated totals that don't match stored values, each with a severity label and a corrective action. Use when the user runs /data-health or asks for a data quality / data health report.
argument-hint: "[optional: table names to limit the check, e.g. orders customers]"
allowed-tools: mcp__database__query
---

# Data Health Check

Produce a data quality report for the connected PostgreSQL database. **Get every fact from the database yourself** using the `database` MCP server's `query` tool (`mcp__database__query`, which takes one `sql` argument). Never ask the user to paste data, export tables or write SQL.

Scope: if `$ARGUMENTS` names tables, check only those. Otherwise check every base table outside `pg_catalog` and `information_schema`.

## Ground rules

1. **Read-only.** Run only `SELECT` statements. Never run `INSERT`, `UPDATE`, `DELETE`, `ALTER`, `DROP`, `TRUNCATE` or `CREATE`. Corrective actions are recommendations for a human to apply.
2. **Real numbers only.** Every count, percentage, id and value in the report must come from a query result in this session. If you didn't query it, don't state it. Never write generic observations such as "there may be duplicates".
3. **If the tool is missing or errors**, stop and tell the user: "The `database` MCP server isn't connected. Run `/mcp` to check it, and make sure `DB_CONNECTION_STRING` is exported in your shell before starting Claude Code." Don't guess at the data.
4. Keep sample ids to at most 5 per finding, and always show the total count.
5. Batch the checks for one table into a single query where you can, using `COUNT(*) FILTER (WHERE …)`, to keep tool calls few.

## Step 1: Discover the schema

Run these two queries first.

**Columns:**

```sql
SELECT c.table_schema, c.table_name, c.column_name, c.data_type, c.is_nullable
FROM information_schema.columns c
JOIN information_schema.tables t
  ON t.table_schema = c.table_schema AND t.table_name = c.table_name
WHERE t.table_type = 'BASE TABLE'
  AND c.table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY c.table_schema, c.table_name, c.ordinal_position;
```

**Keys and constraints:**

```sql
SELECT tc.table_name, tc.constraint_type, kcu.column_name
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu
  ON kcu.constraint_name = tc.constraint_name AND kcu.table_schema = tc.table_schema
WHERE tc.constraint_type IN ('PRIMARY KEY', 'UNIQUE', 'FOREIGN KEY')
  AND tc.table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY tc.table_name, tc.constraint_type;
```

From these results, build three candidate lists. Columns that already have a `NOT NULL` or `UNIQUE` constraint can't break that rule, so skip them for the matching check.

- **Required columns**, for Check 1. Nullable columns that are clearly required:
  - foreign keys, meaning any column in a `FOREIGN KEY` constraint or named `*_id`;
  - identity and contact fields: `email`, `name`, `username`, `phone`;
  - business keys: `order_number`, `invoice_number`, `sku`, `code`, `reference`;
  - money and quantity fields: `amount`, `price`, `unit_price`, `quantity`, `subtotal`, `tax`, `total`, `line_total`;
  - lifecycle fields: `status`, `created_at`.
- **Columns expected to be unique**, for Check 2. Business keys with no `UNIQUE` or `PRIMARY KEY` constraint: `email`, `username`, `order_number`, `invoice_number`, `sku`, `code`, `external_id`, `reference`.
- **Calculated / stored pairs**, for Check 3. Look for these patterns:
  - same row: `quantity * unit_price` should equal `line_total` (or `amount`);
  - same row: `subtotal + tax - discount` should equal `total`. Drop any term whose column doesn't exist;
  - parent and child: `SUM(child.line_total)` grouped by the foreign key should equal `parent.subtotal` (or `parent.total` if the table has no subtotal).

## Step 2: Run the three checks

### Check 1: Null values in required columns

Use one query per table, covering all of its required columns:

```sql
SELECT COUNT(*) AS total_rows,
       COUNT(*) FILTER (WHERE <col_a> IS NULL) AS <col_a>_nulls,
       COUNT(*) FILTER (WHERE <col_b> IS NULL) AS <col_b>_nulls
FROM <table>;
```

For each column with nulls above 0, fetch sample ids:

```sql
SELECT id FROM <table> WHERE <col> IS NULL ORDER BY id LIMIT 5;
```

### Check 2: Duplicate records where uniqueness is expected

For each column expected to be unique:

```sql
SELECT <col> AS value, COUNT(*) AS copies, array_agg(id ORDER BY id) AS ids
FROM <table>
WHERE <col> IS NOT NULL
GROUP BY <col>
HAVING COUNT(*) > 1
ORDER BY copies DESC
LIMIT 20;
```

For text identifiers like `email` and `username`, group by `lower(trim(<col>))` so that differences in case or spacing still count as duplicates.

### Check 3: Calculated totals that don't match stored values

Use a tolerance of 0.01. Leave out rows where any input is NULL, because Check 1 already reports those.

**Same row:**

```sql
SELECT id, quantity * unit_price AS expected, line_total AS stored
FROM order_items
WHERE quantity IS NOT NULL AND unit_price IS NOT NULL AND line_total IS NOT NULL
  AND ABS(quantity * unit_price - line_total) > 0.01
ORDER BY id LIMIT 20;
```

**Parent and child:**

```sql
SELECT p.id, SUM(c.line_total) AS expected, p.subtotal AS stored
FROM orders p JOIN order_items c ON c.order_id = p.id
WHERE p.subtotal IS NOT NULL
GROUP BY p.id, p.subtotal
HAVING ABS(SUM(c.line_total) - p.subtotal) > 0.01
ORDER BY p.id LIMIT 20;
```

Swap in the real table and column names you found in Step 1. Also get the total mismatch count with `SELECT COUNT(*) … WHERE <same condition>`.

## Step 3: Assign severity

Give each finding a severity, using the **highest** rule that applies. A section's severity is the highest severity among its findings.

| Severity | Applies when |
|----------|--------------|
| **High** | The column holds money (totals, prices, amounts, tax); OR it's a key used to join or identify records (foreign keys, `email`, `order_number`, `sku`, `invoice_number`); OR more than 5% of the table's rows are affected |
| **Medium** | Operational fields (`status`, `created_at`, `quantity`); OR 1–5% of rows are affected |
| **Low** | Descriptive fields (`name`, `notes`, `description`) with under 1% of rows affected |

If a check finds nothing, still include its section with "No issues found", **Severity: Low**, and the corrective action "None needed; consider adding a constraint to keep it that way."

## Step 4: Write the report

Use exactly this structure:

```markdown
# Data Health Report
**Database:** <current_database()>  ·  **Run at:** <now()>  ·  **Tables checked:** <n>

## Summary
| # | Check | Findings | Rows affected | Severity |
|---|-------|----------|---------------|----------|
| 1 | Null values in required columns | <n columns> | <n rows> | High/Medium/Low |
| 2 | Duplicate records | <n values> | <n rows> | High/Medium/Low |
| 3 | Calculated total mismatches | <n rules> | <n rows> | High/Medium/Low |

## 1. Null values in required columns: Severity <High/Medium/Low>
| Table.column | Null rows | % of rows | Sample ids | Severity |
|--------------|-----------|-----------|------------|----------|
**Suggested corrective action:** <specific to the findings: backfill source,
then `ALTER TABLE … ALTER COLUMN … SET NOT NULL`; fix the upstream form or API that allows blanks>

## 2. Duplicate records: Severity <…>
| Table.column | Duplicate value | Copies | Row ids | Severity |
**Suggested corrective action:** <merge or delete the extra rows, keeping the oldest id and
re-pointing foreign keys to it, then add a `UNIQUE` constraint or index>

## 3. Calculated totals that don't match stored values: Severity <…>
| Rule | Table | Row id | Expected | Stored | Difference | Severity |
**Suggested corrective action:** <find which side is wrong (inputs or stored total), recompute
from the source of truth, then make it a generated column or enforce it with a CHECK or trigger>

## Next steps
<1–3 prioritised actions, High first>
```

Write the corrective actions for the specific findings, naming the actual tables and columns. Make every corrective action a recommendation, and never run it.
