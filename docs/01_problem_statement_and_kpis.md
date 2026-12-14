# Problem Statement & KPI Definitions

## Problem statement
A retail and e-commerce business sells six product categories across five regions of India. Sales data arrives as
raw CSV exports with duplicate orders, mixed date formats, missing values and sign errors, so management cannot trust
the numbers or quickly answer: *What are we selling, where, and when? Which products drive revenue? Is the business growing?*

**Goal:** build a verified pipeline (pandas cleaning → Oracle star schema → Power BI dashboard) that gives one trusted
view of sales performance, reconciled across all three tools within 0.1%.

## Business questions answered
1. How much did we sell, and how is it trending month to month and year to year?
2. Which regions, categories and products contribute most?
3. How does the festive season affect sales?
4. Who are our highest-value customers?

## KPI definitions
| # | KPI | Definition | Formula |
|---|---|---|---|
| 1 | **Total Sales** | Net revenue after discount | Σ `sales_amount` |
| 2 | **Total Orders** | Number of order lines | COUNT(`order_id`) |
| 3 | **Average Order Value (AOV)** | Revenue per order | Total Sales ÷ Total Orders |
| 4 | **Units Sold** | Items sold | Σ `quantity` |
| 5 | **Sales Growth % (YoY)** | Change vs same period last year | (Sales − Sales PY) ÷ Sales PY |
| 6 | **MoM Growth %** | Change vs previous month | (Sales − Prev Month) ÷ Prev Month |
| 7 | **Active Customers** | Unique buyers | DISTINCTCOUNT(`customer_id`) |
| 8 | **Avg Discount %** | Mean discount given | AVERAGE(`discount`) |

## Slicers (filters)
Region · Category · Year · Month · Payment Method

## Data source
Retail & e-commerce sales CSV (`data/raw_sales.csv`, 12,180 raw rows, Jan 2023 – Dec 2024). Generated to mimic a
Kaggle retail sales file with deliberately injected quality problems so that the cleaning step can be demonstrated.
