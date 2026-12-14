"""Builds expected KPI values, reconciliation checklist, insights summary and charts."""
import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE/"data"/"clean_sales.csv", parse_dates=["order_date"])
raw = pd.read_csv(BASE/"data"/"raw_sales.csv")
fact = pd.read_csv(BASE/"data"/"clean"/"fact_sales.csv")
inr = lambda x: f"₹{x:,.0f}"

total = df.sales_amount.sum(); orders=len(df); aov=total/orders
df["ym"]=df.order_date.dt.to_period("M").astype(str)
m = df.groupby("ym").sales_amount.sum()
yr = df.groupby(df.order_date.dt.year).sales_amount.sum()
reg = df.groupby("region").sales_amount.sum().sort_values(ascending=False)
cat = df.groupby("category").sales_amount.sum().sort_values(ascending=False)
top = df.groupby(["product_name","category"]).sales_amount.sum().sort_values(ascending=False).head(10)
pay = df.groupby("payment_method").sales_amount.sum().sort_values(ascending=False)
q4 = df[df.order_date.dt.month.isin([10,11,12])].sales_amount.sum()/total
growth = (yr.loc[2024]/yr.loc[2023]-1)*100
disc = df.assign(d=df.discount>0).groupby("d").sales_amount.mean()
wk = df.assign(w=df.order_date.dt.weekday>=5).groupby("w").sales_amount.agg(["sum","count"])
best_m = m.idxmax(); worst_m = m.idxmin()

# ---- reconciliation checklist ----
rc = f"""# Reconciliation Checklist (CSV vs Oracle vs Power BI)

Acceptance criterion: **total sales must match the source within 0.1%** (tolerance = ₹{total*0.001:,.2f}).

| Metric | Raw CSV | Clean CSV (expected) | Oracle `fact_sales` | Power BI | Match? |
|---|---|---|---|---|---|
| Row count | {len(raw):,} | **{orders:,}** | ______ | ______ | ☐ |
| Total sales | (dirty - not comparable) | **{total:,.2f}** | ______ | ______ | ☐ |
| Distinct customers | - | {df.customer_id.nunique():,} | ______ | ______ | ☐ |
| Sales 2023 | - | {yr.loc[2023]:,.2f} | ______ | ______ | ☐ |
| Sales 2024 | - | {yr.loc[2024]:,.2f} | ______ | ______ | ☐ |

Raw → clean row bridge: {len(raw):,} raw − {len(raw)-orders:,} removed (duplicates, invalid dates, null qty/price) = {orders:,} clean.

**How to fill the blanks**
- Oracle: `SELECT COUNT(*), ROUND(SUM(sales_amount),2) FROM fact_sales;`
- Power BI: put a Card with `Total Sales` and another with `Total Orders` (no slicers selected).
- Variance % = (Oracle − Clean CSV) ÷ Clean CSV × 100 → must be ≤ 0.1%.

## Expected Top 10 products (must match Oracle Q5 and Power BI Top-N visual)
| Rank | Product | Category | Sales |
|---|---|---|---|
""" + "\n".join(f"| {i} | {n} | {c} | {s:,.2f} |" for i,((n,c),s) in enumerate(top.items(),1)) + f"""

## Expected monthly sales (first 6 months, for spot checks)
| Month | Sales |
|---|---|
""" + "\n".join(f"| {k} | {v:,.2f} |" for k,v in m.head(6).items()) + "\n"
(BASE/"reports"/"reconciliation_checklist.md").write_text(rc, encoding="utf-8")

# ---- insights ----
ins = f"""# Insights Summary - Sales Performance Dashboard

**Period:** {df.order_date.min():%d %b %Y} to {df.order_date.max():%d %b %Y}  |  **Orders:** {orders:,}  |  **Total sales:** {inr(total)}  |  **Avg order value:** {inr(aov)}

## Key findings
1. **Strong growth.** Sales rose from {inr(yr.loc[2023])} in 2023 to {inr(yr.loc[2024])} in 2024, a **{growth:.1f}%** increase.
2. **Festive-season peak.** October–December generate **{q4:.0%}** of all sales; the best month is **{best_m}** ({inr(m.max())}) and the weakest is **{worst_m}** ({inr(m.min())}).
3. **Regional split.** {reg.index[0]} leads with {inr(reg.iloc[0])} ({reg.iloc[0]/total:.0%} of sales); {reg.index[-1]} is smallest at {reg.iloc[-1]/total:.0%}.
4. **Category mix.** {cat.index[0]} is the top category ({cat.iloc[0]/total:.0%}), followed by {cat.index[1]} ({cat.iloc[1]/total:.0%}). {cat.index[-1]} contributes only {cat.iloc[-1]/total:.0%}.
5. **Top product.** **{top.index[0][0]}** ({top.index[0][1]}) is #1 with {inr(top.iloc[0])}. The top 10 products make up {top.sum()/total:.0%} of revenue.
6. **Payments.** {pay.index[0]} is the most-used method ({pay.iloc[0]/total:.0%} of sales).
7. **Weekends.** Weekend days produce {wk.loc[True,'sum']/total:.0%} of sales from 2 of 7 days of the week, so average daily sales are higher on weekends.

## Recommendations
- **Stock up for Q4**: raise inventory and ad budget from late September; the season drives ~{q4:.0%} of the year.
- **Grow {reg.index[-1]} and {reg.index[-2]} regions** with local campaigns; they under-index versus their potential.
- **Protect best sellers**: keep the top-10 products always in stock and bundle them with slow movers in {cat.index[-1]}.
- **Push UPI offers**: it is the dominant payment channel, so cashback offers reach most buyers.
- **Review discount depth**: compare discounted vs non-discounted order value before extending 15–20% discounts.

## Data-quality note
{len(raw)-orders:,} of {len(raw):,} raw rows ({(len(raw)-orders)/len(raw):.1%}) were removed during cleaning (further rows were corrected in place); see `data_quality_report.md`.
"""
(BASE/"reports"/"insights_summary.md").write_text(ins, encoding="utf-8")

# ---- preview charts (the real ones will be built in Power BI) ----
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False})
fig,ax=plt.subplots(figsize=(9,4)); ax.plot(m.index,m.values/1e5,marker="o",color="#1F4E79")
ax.set_title("Monthly sales (₹ lakh)"); ax.set_xticks(range(0,len(m),3)); ax.set_xticklabels(m.index[::3],rotation=45)
fig.tight_layout(); fig.savefig(BASE/"reports"/"chart_monthly_trend.png",dpi=130); plt.close()
fig,ax=plt.subplots(figsize=(6,4)); ax.bar(reg.index,reg.values/1e5,color="#1F4E79"); ax.set_title("Sales by region (₹ lakh)")
fig.tight_layout(); fig.savefig(BASE/"reports"/"chart_region.png",dpi=130); plt.close()
fig,ax=plt.subplots(figsize=(8,4.5)); t=top.iloc[::-1]; ax.barh([f"{n}" for (n,c) in t.index],t.values/1e5,color="#2E75B6"); ax.set_title("Top 10 products (₹ lakh)")
fig.tight_layout(); fig.savefig(BASE/"reports"/"chart_top10.png",dpi=130); plt.close()

# ---- star schema diagram ----
fig,ax=plt.subplots(figsize=(11,6.5)); ax.axis("off"); ax.set_xlim(0,11); ax.set_ylim(0,6.5)
def box(x,y,w,title,cols,color):
    h=0.85+0.3*len(cols)
    ax.add_patch(plt.Rectangle((x,y-h),w,h,fc="white",ec=color,lw=2))
    ax.add_patch(plt.Rectangle((x,y-0.4),w,0.4,fc=color,ec=color))
    ax.text(x+w/2,y-0.2,title,ha="center",va="center",color="white",weight="bold",fontsize=10)
    for i,c in enumerate(cols): ax.text(x+0.1,y-0.7-0.3*i,c,fontsize=8.5,va="center")
    return (x,y,w,h)
box(4.1,5.9,2.8,"FACT_SALES",["PK  order_id","FK  date_key","FK  customer_id","FK  product_id","quantity","unit_price","discount","sales_amount","payment_method"],"#C00000")
box(0.3,5.9,2.7,"DIM_DATE",["PK  date_key","full_date","day_of_month","month_num / month_name","quarter_num","year_num","day_name","is_weekend"],"#1F4E79")
box(8.0,5.9,2.7,"DIM_PRODUCT",["PK  product_id","product_name","category","list_price"],"#1F4E79")
box(8.0,3.3,2.7,"DIM_CUSTOMER",["PK  customer_id","customer_name","region","state"],"#1F4E79")
for (x1,y1,x2,y2) in [(4.1,4.3,3.0,4.3),(6.9,4.9,8.0,4.9),(6.9,3.4,8.0,2.5)]:
    ax.annotate("",xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle="-|>",color="#555",lw=1.5))
ax.text(5.5,0.4,"Star schema: one fact table (sales) surrounded by three dimensions. Arrows show many-to-one relationships.",ha="center",fontsize=9,style="italic")
fig.savefig(BASE/"docs"/"star_schema.png",dpi=140,bbox_inches="tight"); plt.close()
print(f"total={total:,.2f} orders={orders} growth={growth:.1f}% q4={q4:.1%} top={top.index[0]} reg={list(reg.index)}")
