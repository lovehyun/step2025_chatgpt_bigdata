# 6_3_preprocess_kpi.py
import pandas as pd

df = pd.read_csv("books_100.csv")

# 타입 표준화
df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")
df["rating"]    = pd.to_numeric(df["rating"], errors="coerce").astype("Int64")
df["stock_qty"] = pd.to_numeric(df["stock_qty"], errors="coerce").astype("Int64")
df["category"]  = df["category"].astype("string")

# 결측표
na = df.isna().mean().mul(100).round(2).reset_index()
na.columns = ["column","null_rate_%"]
na.to_csv("na_summary.csv", index=False, encoding="utf-8-sig")

# KPI 1: 카테고리별
k1 = (df.groupby("category", observed=True)
        .agg(cnt=("title","size"), avg_price=("price_gbp","mean"), avg_rating=("rating","mean"))
        .reset_index())
k1["kpi"] = "by_category"

# KPI 2: 평점별
k2 = (df.groupby("rating")
        .agg(cnt=("title","size"), avg_price=("price_gbp","mean"))
        .reset_index())
k2["kpi"] = "by_rating"

# KPI 3: 가격구간별
df["price_bin"] = pd.cut(df["price_gbp"], [0,20,40,1000], include_lowest=True)
k3 = (df.groupby("price_bin", observed=True)
        .agg(cnt=("title","size"), avg_price=("price_gbp","mean"), avg_rating=("rating","mean"))
        .reset_index())
k3["kpi"] = "by_price_bin"

kpi = pd.concat([k1, k2, k3], ignore_index=True)
kpi.to_csv("kpi_tables.csv", index=False, encoding="utf-8-sig")

print("saved: na_summary.csv, kpi_tables.csv")
print(kpi.head(10).to_string(index=False))
