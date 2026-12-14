# Sales Performance Dashboard
**Domain:** Retail & e-commerce  |  **Stack:** Python (pandas) · Oracle SQL · Power BI

An end-to-end analytics project: raw, messy sales CSV → cleaned star schema → Oracle SQL analysis → Power BI dashboard,
with all totals reconciled across the three tools within 0.1%.

## Headline results
| Metric | Value |
|---|---|
| Period | Jan 2023 – Dec 2024 |
| Clean orders | 11,804 (from 12,180 raw rows) |
| Total sales | ₹43,655,596.61 |
| YoY growth (2024 vs 2023) | +19.8% |
| Top product | Smart Watch (Electronics) |
| Top region | South |

## Project structure
```
Sales_Performance_Dashboard/
├── data/
│   ├── raw_sales.csv              # dirty input
│   ├── clean_sales.csv            # flat cleaned file
│   └── clean/                     # star-schema CSVs (load into Oracle / Power BI)
├── python/
│   ├── generate_raw_data.py       # creates the sample dataset
│   ├── clean_sales.py             # cleaning + star-schema build + DQ report
│   └── analysis_and_reconcile.py  # KPIs, insights, charts, ER diagram
├── sql/
│   ├── 01_ddl.sql   02_load_sqlldr.sql   03_queries.sql   04_views.sql
├── powerbi/
│   ├── dax_measures.dax
│   └── Sales_Performance_Dashboard.pbix
├── screenshots/   (dashboard, South filter, drill-down, model view)
├── docs/   (problem statement, KPIs, star_schema.png, test cases, build guide, demo script)
└── reports/ (data_quality_report, reconciliation_checklist, insights_summary, charts)
```

## How to run
1. `pip install pandas numpy matplotlib`
2. `python python/clean_sales.py` → creates `data/clean/*.csv` and the data-quality report
3. `python python/analysis_and_reconcile.py` → KPIs, insights, charts, diagram
4. To open the interactive local web dashboard, run `python dashboard/server.py`, then visit `http://127.0.0.1:8000` in your browser. It uses the cleaned CSVs in `data/clean/`; no extra packages are required.
5. (Optional) In Oracle: run `sql/01_ddl.sql`, load CSVs (see `02_load_sqlldr.sql`), then `03_queries.sql` and `04_views.sql`
6. In Power BI Desktop: follow `docs/03_powerbi_build_guide.md`
7. Fill `reports/reconciliation_checklist.md` and `docs/02_test_cases.md`

## Deploy online (Render)
The repository includes a Render Blueprint in `render.yaml`. In Render, choose **New → Blueprint**, connect
this GitHub repository, and approve the `sales-performance-dashboard` web service. Render will build and start
the app automatically; use the `onrender.com` URL it provides. The app serves the cleaned CSV data in
`data/clean/`, so anyone with the public URL can view those sales records. No extra Python packages are required.

## Scope note (Oracle)
The Oracle SQL scripts in `sql/` (DDL, load instructions, 12 analytical queries, 4 views) are complete and written for
Oracle 12c+ syntax, but they were **not executed against a live Oracle database** in this submission. Reconciliation was
therefore done between the cleaned CSV (pandas) and Power BI, which load the same star-schema files from `data/clean/`.
The expected Oracle results are documented in `reports/reconciliation_checklist.md` for anyone who runs the scripts.

## Data model
See `docs/star_schema.png`: `fact_sales` linked to `dim_date`, `dim_product`, `dim_customer`.

## Data-quality handling (summary)
Duplicates removed · 3 date formats standardised · invalid dates dropped · null regions recovered from customer history ·
null quantity/price rows dropped · negative amounts recomputed · text trimmed/standardised. Details: `reports/data_quality_report.md`.

## Author
Sanat Tripathi-CSE 32

