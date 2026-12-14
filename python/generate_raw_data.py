"""Generates a realistic, intentionally 'dirty' retail & e-commerce sales CSV.
Used because the Kaggle file can't be downloaded here. Replace data/raw_sales.csv with a
Kaggle retail file (same column names, or edit COLUMN_MAP in clean_sales.py) if your course requires it."""
import numpy as np, pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
BASE = Path(__file__).resolve().parent.parent
N = 12000

catalog = {
 "Electronics":    [("Wireless Earbuds",2499),("Smart Watch",5999),("Bluetooth Speaker",1899),("Power Bank 20000mAh",1499),("Webcam HD",2199)],
 "Fashion":        [("Men's Running Shoes",2799),("Denim Jacket",2299),("Women's Handbag",1899),("Cotton T-Shirt",599),("Sunglasses",1299)],
 "Home & Kitchen": [("Air Fryer",4499),("Mixer Grinder",3299),("Non-Stick Cookware Set",2599),("Vacuum Cleaner",6999),("Water Bottle Set",799)],
 "Beauty":         [("Face Serum",899),("Hair Dryer",1599),("Perfume 100ml",1999),("Skincare Combo",1799),("Electric Trimmer",1399)],
 "Sports":         [("Yoga Mat",699),("Dumbbell Set 10kg",1899),("Badminton Racket",1199),("Cricket Bat",2899),("Fitness Band",1999)],
 "Books":          [("Data Science Handbook",899),("SQL Mastery Guide",599),("Python for Analysts",749),("Business Strategy Book",499),("Self-Growth Bestseller",399)],
}
cat_weight = {"Electronics":.26,"Fashion":.22,"Home & Kitchen":.18,"Beauty":.12,"Sports":.12,"Books":.10}
products = [(c,n,p) for c,l in catalog.items() for n,p in l]

regions = {"North":["Delhi","Uttar Pradesh","Punjab","Haryana"],
           "South":["Karnataka","Tamil Nadu","Kerala","Telangana"],
           "East":["West Bengal","Odisha","Bihar","Assam"],
           "West":["Maharashtra","Gujarat","Rajasthan","Goa"],
           "Central":["Madhya Pradesh","Chhattisgarh"]}
reg_w = {"North":.27,"South":.28,"East":.14,"West":.25,"Central":.06}

# customers
n_cust = 1500
first = ["Aarav","Vivaan","Aditya","Ishaan","Kabir","Ananya","Diya","Meera","Saanvi","Riya","Rohan","Neha","Karan","Pooja","Arjun","Sneha","Rahul","Priya","Vikram","Anjali"]
last  = ["Sharma","Verma","Gupta","Singh","Patel","Reddy","Nair","Das","Mehta","Iyer","Khan","Joshi","Rao","Bose","Kapoor"]
cust = pd.DataFrame({"customer_id":[f"C{1000+i}" for i in range(n_cust)]})
cust["customer_name"] = [f"{rng.choice(first)} {rng.choice(last)}" for _ in range(n_cust)]
cust["region"] = rng.choice(list(reg_w), n_cust, p=list(reg_w.values()))
cust["state"] = [rng.choice(regions[r]) for r in cust.region]

# dates with seasonality + growth
days = pd.date_range("2023-01-01","2024-12-31")
season = {1:.9,2:.85,3:.95,4:.95,5:1.0,6:.95,7:1.0,8:1.05,9:1.05,10:1.3,11:1.5,12:1.4}
w = np.array([season[d.month]*(1+0.25*(d.year-2023)) * (1.15 if d.weekday()>=5 else 1) for d in days])
dates = rng.choice(days, N, p=w/w.sum())

# products
cat_pick = rng.choice(list(cat_weight), N, p=list(cat_weight.values()))
rows=[]
for c in cat_pick:
    n,p = catalog[c][rng.integers(0,5)]
    rows.append((c,n,p))
df = pd.DataFrame(rows, columns=["category","product_name","unit_price"])
df["unit_price"] = (df.unit_price * rng.uniform(0.95,1.05,N)).round(2)
df["order_id"] = [f"ORD{100001+i}" for i in range(N)]
df["order_date"] = pd.to_datetime(dates)
cs = cust.iloc[rng.integers(0,n_cust,N)].reset_index(drop=True)
df = pd.concat([df, cs], axis=1)
df["quantity"] = rng.choice([1,2,3,4,5],N,p=[.55,.25,.1,.06,.04])
df["discount"] = rng.choice([0,0.05,0.10,0.15,0.20],N,p=[.45,.2,.18,.1,.07])
df["sales_amount"] = (df.quantity*df.unit_price*(1-df.discount)).round(2)
df["payment_method"] = rng.choice(["UPI","Credit Card","Debit Card","Cash on Delivery","Net Banking"],N,p=[.38,.24,.16,.14,.08])
df = df[["order_id","order_date","customer_id","customer_name","region","state","category","product_name",
         "quantity","unit_price","discount","sales_amount","payment_method"]]

# ---------- inject data-quality problems ----------
raw = df.copy()
raw["order_date"] = raw.order_date.dt.strftime("%Y-%m-%d")
idx = rng.permutation(N)
# mixed date formats
for i in idx[:int(.07*N)]:   raw.at[i,"order_date"] = pd.to_datetime(raw.at[i,"order_date"]).strftime("%d/%m/%Y")
for i in idx[int(.07*N):int(.12*N)]: raw.at[i,"order_date"] = pd.to_datetime(raw.at[i,"order_date"]).strftime("%d-%b-%Y")
bad = idx[int(.12*N):int(.12*N)+40]
raw.loc[bad,"order_date"] = rng.choice(["2023-13-45","N/A","31/02/2024","not available"],len(bad))
# nulls
raw.loc[rng.choice(N,int(.015*N),replace=False),"region"] = np.nan
raw.loc[rng.choice(N,int(.008*N),replace=False),"quantity"] = np.nan
raw.loc[rng.choice(N,int(.005*N),replace=False),"unit_price"] = np.nan
# negative amounts
neg = rng.choice(N,int(.006*N),replace=False)
raw.loc[neg,"sales_amount"] = -raw.loc[neg,"sales_amount"]
# messy text
m = rng.choice(N,int(.03*N),replace=False)
raw.loc[m,"category"] = raw.loc[m,"category"].str.lower()
m = rng.choice(N,int(.03*N),replace=False)
raw.loc[m,"region"] = raw.loc[m,"region"].map(lambda x: f"  {x.upper()} " if isinstance(x,str) else x)
# duplicates
dup = raw.sample(int(.015*N), random_state=1)
raw = pd.concat([raw,dup]).sample(frac=1, random_state=7).reset_index(drop=True)

raw.to_csv(BASE/"data"/"raw_sales.csv", index=False)
print("raw rows:", len(raw))
