# Reconciliation Checklist (CSV vs Oracle vs Power BI)

> **Oracle column: not run** (Oracle step skipped; scripts provided in `sql/`). Reconcile CSV vs Power BI.

Acceptance criterion: **total sales must match the source within 0.1%** (tolerance = ₹43,655.60).

| Metric | Raw CSV | Clean CSV (expected) | Oracle `fact_sales` | Power BI | Match? |
|---|---|---|---|---|---|
| Row count | 12,180 | **11,804** | ______ | ______ | ☐ |
| Total sales | (dirty - not comparable) | **43,655,596.61** | ______ | ______ | ☐ |
| Distinct customers | - | 1,500 | ______ | ______ | ☐ |
| Sales 2023 | - | 19,857,856.67 | ______ | ______ | ☐ |
| Sales 2024 | - | 23,797,739.94 | ______ | ______ | ☐ |

Raw → clean row bridge: 12,180 raw − 376 removed (duplicates, invalid dates, null qty/price) = 11,804 clean.

**How to fill the blanks**
- Oracle: `SELECT COUNT(*), ROUND(SUM(sales_amount),2) FROM fact_sales;`
- Power BI: put a Card with `Total Sales` and another with `Total Orders` (no slicers selected).
- Variance % = (Oracle − Clean CSV) ÷ Clean CSV × 100 → must be ≤ 0.1%.

## Expected Top 10 products (must match Oracle Q5 and Power BI Top-N visual)
| Rank | Product | Category | Sales |
|---|---|---|---|
| 1 | Smart Watch | Electronics | 5,727,505.69 |
| 2 | Vacuum Cleaner | Home & Kitchen | 5,053,965.59 |
| 3 | Air Fryer | Home & Kitchen | 3,155,843.45 |
| 4 | Wireless Earbuds | Electronics | 2,555,837.43 |
| 5 | Men's Running Shoes | Fashion | 2,314,651.70 |
| 6 | Webcam HD | Electronics | 2,179,312.81 |
| 7 | Mixer Grinder | Home & Kitchen | 2,114,449.89 |
| 8 | Denim Jacket | Fashion | 2,036,419.44 |
| 9 | Bluetooth Speaker | Electronics | 1,993,546.48 |
| 10 | Non-Stick Cookware Set | Home & Kitchen | 1,909,439.14 |

## Expected monthly sales (first 6 months, for spot checks)
| Month | Sales |
|---|---|
| 2023-01 | 1,384,683.87 |
| 2023-02 | 1,156,966.39 |
| 2023-03 | 1,130,618.98 |
| 2023-04 | 1,387,178.35 |
| 2023-05 | 1,575,879.88 |
| 2023-06 | 1,604,204.68 |
