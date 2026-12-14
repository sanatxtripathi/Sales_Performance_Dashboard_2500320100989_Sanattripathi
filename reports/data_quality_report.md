# Data Quality Report

**Source:** `data/raw_sales.csv`  |  **Cleaned by:** `python/clean_sales.py`

## 1. Summary

| Check | Result |
|---|---|
| Raw rows | 12,180 |
| Null values (raw) - region | 182 |
| Null values (raw) - quantity | 96 |
| Null values (raw) - unit_price | 61 |
| Negative sales_amount (raw) | 73 |
| Rows with inconsistent text case/spaces fixed | 728 |
| Duplicate rows removed | 180 |
| Rows with non-standard date format converted | 1,445 |
| Rows dropped - invalid/unparseable date | 40 |
| Null region recovered from customer's other orders | 178 |
| Null region left as 'Unknown' | 0 |
| Rows dropped - null quantity/unit_price | 156 |
| Negative sales_amount corrected (recomputed) | 71 |
| Rows where sales_amount differed from qty*price*(1-disc) | 71 |
| Clean rows | 11,804 |
| Total sales (clean) | 43,655,596.61 |

**Rows removed in total:** 376 (3.09% of raw data). Every removal is justified below.

## 2. Issues found and how each was handled

| # | Issue | Rule applied | Why |
|---|---|---|---|
| 1 | Duplicate rows (same `order_id`) | Kept first occurrence | An order line must be counted once or sales are inflated |
| 2 | Dates in 3 formats + invalid dates | Converted to `YYYY-MM-DD`; invalid rows dropped | Dates cannot be guessed; wrong dates would corrupt trend charts |
| 3 | Null `region` | Recovered from the same customer's other orders, else `Unknown` | Keeps sales in regional totals |
| 4 | Null `quantity` / `unit_price` | Row dropped | Sales value cannot be reliably rebuilt |
| 5 | Negative `sales_amount` | Recomputed as qty x price x (1 - discount) | Sign-flip entry errors; components were valid |
| 6 | Inconsistent text (`electronics`, `  NORTH `) | Trimmed + Title Case | Prevents the same category appearing as two slicer values |

## 3. Date formats found (before cleaning)

| Format | Rows |
|---|---|
| ISO (YYYY-MM-DD) | 10,533 |
| DD/MM/YYYY | 845 |
| DD-Mon-YYYY | 600 |

## 4. Post-clean validation (all passed)

- No negative `sales_amount` or non-positive `quantity`
- No duplicate `order_id`
- No null dates, quantities or prices
- Every `fact_sales` row joins to `dim_date`, `dim_product`, `dim_customer`