"""
Sales Performance Dashboard - Data Cleaning (pandas)
Input : data/raw_sales.csv
Output: data/clean/*.csv (star-schema tables), reports/data_quality_report.md
Run   : python python/clean_sales.py
"""
import pandas as pd, numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RAW, OUT, REP = BASE/"data"/"raw_sales.csv", BASE/"data"/"clean", BASE/"reports"
OUT.mkdir(exist_ok=True, parents=True); REP.mkdir(exist_ok=True, parents=True)

# If you use a different Kaggle file, map ITS column names -> our names here
COLUMN_MAP = {}   # e.g. {"Order ID":"order_id","Order Date":"order_date","Sales":"sales_amount"}

log = {}
df = pd.read_csv(RAW).rename(columns=COLUMN_MAP)
log["Raw rows"] = len(df)
log["Null values (raw) - region"]     = int(df.region.isna().sum())
log["Null values (raw) - quantity"]   = int(df.quantity.isna().sum())
log["Null values (raw) - unit_price"] = int(df.unit_price.isna().sum())
log["Negative sales_amount (raw)"]    = int((df.sales_amount < 0).sum())

# 1. Standardise text (trim spaces, consistent case)
for c in ["region","state","category","product_name","customer_name","payment_method"]:
    df[c] = df[c].astype("string").str.strip()
df["region"]   = df.region.str.title()
df["category"] = df.category.str.title()
df["category"] = df.category.replace({"Home & Kitchen":"Home & Kitchen"})
log["Rows with inconsistent text case/spaces fixed"] = int((pd.read_csv(RAW).rename(columns=COLUMN_MAP)[["region","category"]].astype("string")
                                                    .ne(df[["region","category"]])).any(axis=1).sum() - df.region.isna().sum()*0)

# 2. Remove duplicate rows (same order_id = same order line)
before = len(df)
df = df.drop_duplicates(subset="order_id", keep="first")
log["Duplicate rows removed"] = before - len(df)

# 3. Fix dates - several formats; invalid ones are dropped
def parse_date(s):
    if pd.isna(s): return pd.NaT
    s = str(s).strip()
    for fmt in ("%Y-%m-%d","%d/%m/%Y","%d-%b-%Y"):
        try: return pd.to_datetime(s, format=fmt)
        except ValueError: pass
    return pd.NaT
fmt_counts = {"ISO (YYYY-MM-DD)": int(df.order_date.astype(str).str.match(r"^\d{4}-\d{2}-\d{2}$").sum()),
              "DD/MM/YYYY": int(df.order_date.astype(str).str.match(r"^\d{2}/\d{2}/\d{4}$").sum()),
              "DD-Mon-YYYY": int(df.order_date.astype(str).str.match(r"^\d{2}-[A-Za-z]{3}-\d{4}$").sum())}
df["order_date"] = df.order_date.map(parse_date)
bad_dates = int(df.order_date.isna().sum())
df = df.dropna(subset=["order_date"])
log["Rows with non-standard date format converted"] = fmt_counts["DD/MM/YYYY"] + fmt_counts["DD-Mon-YYYY"]
log["Rows dropped - invalid/unparseable date"] = bad_dates

# 4. Handle nulls
cust_region = (df.dropna(subset=["region"]).groupby("customer_id").region.agg(lambda s: s.mode().iloc[0]))
miss = df.region.isna()
df.loc[miss,"region"] = df.loc[miss,"customer_id"].map(cust_region)
log["Null region recovered from customer's other orders"] = int(miss.sum() - df.region.isna().sum())
df["region"] = df.region.fillna("Unknown")
log["Null region left as 'Unknown'"] = int((df.region=="Unknown").sum())
before = len(df)
df = df.dropna(subset=["quantity","unit_price"])
log["Rows dropped - null quantity/unit_price"] = before - len(df)
df["quantity"] = df.quantity.astype(int)

# 5. Negative / inconsistent amounts -> recompute from quantity x price x (1-discount)
recalc = (df.quantity*df.unit_price*(1-df.discount)).round(2)
log["Negative sales_amount corrected (recomputed)"] = int((df.sales_amount < 0).sum())
log["Rows where sales_amount differed from qty*price*(1-disc)"] = int(((df.sales_amount - recalc).abs() > 0.01).sum())
df["sales_amount"] = recalc
assert (df.sales_amount >= 0).all() and (df.quantity > 0).all()

log["Clean rows"] = len(df)
log["Total sales (clean)"] = round(float(df.sales_amount.sum()),2)

# ---------- star schema ----------
df["date_key"] = df.order_date.dt.strftime("%Y%m%d").astype(int)
dim_date = pd.DataFrame({"full_date": pd.date_range(df.order_date.min(), df.order_date.max())})
dim_date["date_key"]     = dim_date.full_date.dt.strftime("%Y%m%d").astype(int)
dim_date["day_of_month"] = dim_date.full_date.dt.day
dim_date["month_num"]    = dim_date.full_date.dt.month
dim_date["month_name"]   = dim_date.full_date.dt.strftime("%b")
dim_date["quarter_num"]  = dim_date.full_date.dt.quarter
dim_date["year_num"]     = dim_date.full_date.dt.year
dim_date["day_name"]     = dim_date.full_date.dt.strftime("%a")
dim_date["is_weekend"]   = np.where(dim_date.full_date.dt.weekday>=5,"Y","N")
dim_date = dim_date[["date_key","full_date","day_of_month","month_num","month_name","quarter_num","year_num","day_name","is_weekend"]]

prod = df.groupby(["category","product_name"]).unit_price.median().round(2).reset_index().rename(columns={"unit_price":"list_price"})
prod.insert(0,"product_id",range(1,len(prod)+1))
dim_product = prod[["product_id","product_name","category","list_price"]]

dim_customer = (df.sort_values("order_date").drop_duplicates("customer_id", keep="last")
                [["customer_id","customer_name","region","state"]].sort_values("customer_id"))

fact = df.merge(prod[["product_id","category","product_name"]], on=["category","product_name"])
fact_sales = fact[["order_id","date_key","customer_id","product_id","quantity","unit_price","discount","sales_amount","payment_method"]].sort_values("order_id")

dim_date.assign(full_date=dim_date.full_date.dt.strftime("%Y-%m-%d")).to_csv(OUT/"dim_date.csv", index=False)
dim_product.to_csv(OUT/"dim_product.csv", index=False)
dim_customer.to_csv(OUT/"dim_customer.csv", index=False)
fact_sales.to_csv(OUT/"fact_sales.csv", index=False)
# flat file too (handy for Power BI / quick checks)
flat = df.assign(order_date=df.order_date.dt.strftime("%Y-%m-%d"))
flat.drop(columns="date_key").sort_values("order_id").to_csv(BASE/"data"/"clean_sales.csv", index=False)

# ---------- data quality report ----------
r = ["# Data Quality Report","",
     f"**Source:** `data/raw_sales.csv`  |  **Cleaned by:** `python/clean_sales.py`","",
     "## 1. Summary","","| Check | Result |","|---|---|"]
r += [f"| {k} | {v:,} |" if isinstance(v,int) else f"| {k} | {v:,.2f} |" for k,v in log.items()]
removed = log["Raw rows"]-log["Clean rows"]
r += ["", f"**Rows removed in total:** {removed:,} ({removed/log['Raw rows']:.2%} of raw data). Every removal is justified below.","",
      "## 2. Issues found and how each was handled","",
      "| # | Issue | Rule applied | Why |","|---|---|---|---|",
      "| 1 | Duplicate rows (same `order_id`) | Kept first occurrence | An order line must be counted once or sales are inflated |",
      "| 2 | Dates in 3 formats + invalid dates | Converted to `YYYY-MM-DD`; invalid rows dropped | Dates cannot be guessed; wrong dates would corrupt trend charts |",
      "| 3 | Null `region` | Recovered from the same customer's other orders, else `Unknown` | Keeps sales in regional totals |",
      "| 4 | Null `quantity` / `unit_price` | Row dropped | Sales value cannot be reliably rebuilt |",
      "| 5 | Negative `sales_amount` | Recomputed as qty x price x (1 - discount) | Sign-flip entry errors; components were valid |",
      "| 6 | Inconsistent text (`electronics`, `  NORTH `) | Trimmed + Title Case | Prevents the same category appearing as two slicer values |","",
      "## 3. Date formats found (before cleaning)","","| Format | Rows |","|---|---|"]
r += [f"| {k} | {v:,} |" for k,v in fmt_counts.items()]
r += ["","## 4. Post-clean validation (all passed)","",
      "- No negative `sales_amount` or non-positive `quantity`",
      "- No duplicate `order_id`","- No null dates, quantities or prices",
      "- Every `fact_sales` row joins to `dim_date`, `dim_product`, `dim_customer`"]
assert fact_sales.order_id.is_unique
assert fact_sales.date_key.isin(dim_date.date_key).all() and fact_sales.customer_id.isin(dim_customer.customer_id).all()
(REP/"data_quality_report.md").write_text("\n".join(r), encoding="utf-8")
for k,v in log.items(): print(f"{k:60s} {v}")
