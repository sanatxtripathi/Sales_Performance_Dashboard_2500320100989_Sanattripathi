# Power BI Build Guide (≈ 60–90 minutes)

You need **Power BI Desktop** (free from Microsoft Store). The `.pbix` file must be built by you; this guide gives exact clicks.

## Step 1 - Load the data
**Option A (no Oracle needed, fastest):** Home → Get data → Text/CSV → load all 4 files from `data/clean/`:
`fact_sales.csv`, `dim_date.csv`, `dim_product.csv`, `dim_customer.csv` → **Load**.

**Option B (full marks, uses Oracle):** Get data → Oracle database → server `localhost/XE` → choose the 4 tables
(or the views from `04_views.sql`). Needs Oracle client installed.

## Step 2 - Fix data types (Transform data / Power Query)
- `dim_date[full_date]` → **Date**; `fact_sales[date_key]` and `dim_date[date_key]` → Whole number
- `discount`, `unit_price`, `sales_amount` → Decimal number
- Close & Apply

## Step 3 - Model (Model view)
Create relationships (many-to-one, single direction, from fact to dimension):
- `fact_sales[date_key]` → `dim_date[date_key]`
- `fact_sales[customer_id]` → `dim_customer[customer_id]`
- `fact_sales[product_id]` → `dim_product[product_id]`

Select `dim_date` → Table tools → **Mark as date table** → `full_date`.
Select `dim_date[month_name]` → Column tools → **Sort by column** → `month_num`.

## Step 4 - Measures
Paste each measure from `powerbi/dax_measures.dax` (Home → New measure).

## Step 5 - Page layout (one page, 16:9)
| Position | Visual | Fields |
|---|---|---|
| Top row | **5 KPI Cards** | Total Sales, Total Orders, Avg Order Value, Units Sold, YoY Growth % |
| Left slicers | **3+ Slicers** | `dim_customer[region]`, `dim_product[category]`, `dim_date[year_num]` (+ payment_method) |
| Middle | **Line chart** (trend) | X = date hierarchy (Year > Quarter > Month), Y = Total Sales → enable **drill-down** |
| Middle-right | **Clustered column / map** | Axis = `region`, Values = Total Sales |
| Bottom-left | **Bar chart - Top 10 Products** | Axis = `product_name`, Values = Total Sales → Filters pane → Top N = 10 by Total Sales |
| Bottom-right | **Donut** | Legend = `category`, Values = Total Sales |
| Optional | **Table** | region, Total Sales, % of Total Sales, MoM Growth % |

## Step 6 - Polish
- Title: "Sales Performance Dashboard"; consistent blue theme (View → Themes)
- Format numbers: cards as `₹#,0,,"M"`-style or use Display units = Millions
- Turn on tooltips; align visuals (Format → Align)
- Save as `Sales_Performance_Dashboard.pbix`

## Step 7 - Reconcile & test
Fill `reports/reconciliation_checklist.md` and run `docs/02_test_cases.md`. Take screenshots of: the dashboard,
Oracle result of `SELECT COUNT(*), SUM(sales_amount) FROM fact_sales`, and the cards.
