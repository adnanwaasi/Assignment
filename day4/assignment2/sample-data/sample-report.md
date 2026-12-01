# Data Health Report
**Database:** shop_demo  ·  **Tables checked:** 4 (`customers`, `products`, `orders`, `order_items`)

> This is example output from running `/data-health` against `seed.sql`. Every number below comes from the skill's queries, run against that seed data in PostgreSQL 16.

## Summary
| # | Check | Findings | Rows affected | Severity |
|---|-------|----------|---------------|----------|
| 1 | Null values in required columns | 3 columns | 3 rows | **High** |
| 2 | Duplicate records | 3 values | 6 rows | **High** |
| 3 | Calculated total mismatches | 3 rules | 3 rows | **High** |

## 1. Null values in required columns: Severity High
| Table.column | Null rows | % of rows | Sample ids | Severity |
|--------------|-----------|-----------|------------|----------|
| `customers.email` | 1 | 20% | 3 | High |
| `orders.customer_id` | 1 | 20% | 3 | High |
| `orders.status` | 1 | 20% | 4 | High |

**Suggested corrective action:** Link order 3 back to its customer using the payment or shipping record, and get the missing email for customer 3. Set `orders.status` for order 4 from its payment state. Then run `ALTER TABLE … ALTER COLUMN … SET NOT NULL` on all three columns, and require these fields in the checkout form and API.

## 2. Duplicate records: Severity High
| Table.column | Duplicate value | Copies | Row ids | Severity |
|--------------|-----------------|--------|---------|----------|
| `customers.email` | asha@example.com | 2 | 1, 4 | High |
| `orders.order_number` | ORD-1002 | 2 | 2, 5 | High |
| `products.sku` | SKU-100 | 2 | 1, 3 | High |

**Suggested corrective action:** Merge customer 4 into customer 1, and product 3 into product 1, re-pointing any orders and order items to the kept id. Check whether order 5 is a double-submitted copy of order 2. If it is, refund it and delete it. Then add `UNIQUE` constraints on `customers(lower(email))`, `orders(order_number)` and `products(sku)`.

## 3. Calculated totals that don't match stored values: Severity High
| Rule | Table | Row id | Expected | Stored | Difference | Severity |
|------|-------|--------|----------|--------|------------|----------|
| `quantity × unit_price = line_total` | order_items | 4 | 50.00 | 45.00 | −5.00 | High |
| `subtotal + tax = total` | orders | 4 | 141.60 | 150.00 | +8.40 | High |
| `SUM(order_items.line_total) = subtotal` | orders | 3 | 45.00 | 50.00 | +5.00 | High |

**Suggested corrective action:** Order item 4's `line_total` is wrong (2 × 25.00 = 50.00). Fixing it to 50.00 also resolves the order 3 subtotal mismatch. For order 4, check the invoice to see whether the tax or the total is wrong, then correct it. To stop this recurring, make `line_total` a generated column (`GENERATED ALWAYS AS (quantity * unit_price) STORED`) and add `CHECK (total = subtotal + tax)` on `orders`.

## Next steps
1. Fix the duplicate `ORD-1002` order first. It may mean a customer was charged twice.
2. Correct order item 4 and order 4's total, then add the generated column and CHECK constraint.
3. Backfill the three NULLs, then add `NOT NULL` and `UNIQUE` constraints so these issues can't come back.
