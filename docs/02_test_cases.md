# Test Cases & Verification

| ID | Area | Test | Expected | Result (fill after running) |
|---|---|---|---|---|
| TC01 | Python | Duplicate `order_id` after cleaning | 0 duplicates | ☐ Pass |
| TC02 | Python | Null dates / quantity / price after cleaning | 0 nulls | ☐ Pass |
| TC03 | Python | Negative `sales_amount` after cleaning | 0 rows | ☐ Pass |
| TC04 | Python | Date format errors (`DD/MM/YYYY`, `DD-Mon-YYYY`, invalid) | All converted to ISO; 40 invalid rows dropped | ☐ Pass |
| TC05 | Oracle (not run) | Row counts after load | dim_date 731, dim_product 30, dim_customer ≤1500, fact_sales 11,804 | ☐ Pass |
| TC06 | Oracle (not run) | Orphan rows (Q12) | 0 | ☐ Pass |
| TC07 | Oracle (not run) | Top-10 products (Q5) | Matches `reports/reconciliation_checklist.md` | ☐ Pass |
| TC08 | Reconcile | Total sales CSV vs Oracle | Variance ≤ 0.1% | ☐ Pass |
| TC09 | Reconcile | Total sales Oracle vs Power BI card | Variance ≤ 0.1% | ☐ Pass |
| TC10 | Reconcile | Row count CSV = Oracle = Power BI | 11,804 everywhere | ☐ Pass |
| TC11 | Power BI | Region slicer: pick "South" | All visuals update; total ≈ ₹12.77M | ☐ Pass |
| TC12 | Power BI | Category + Year slicers together | Cards, trend and Top-10 all filter | ☐ Pass |
| TC13 | Power BI | Clear all slicers | Totals return to full values | ☐ Pass |
| TC14 | Power BI | Drill-down Year → Quarter → Month on trend chart | Works; month sums equal year total | ☐ Pass |
| TC15 | Power BI | Top 10 products visual | Matches Oracle Q5 order and values | ☐ Pass |
