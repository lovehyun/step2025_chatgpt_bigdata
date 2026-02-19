# 6_5_part2_kpi.py
# PART 2 산출물 통합 생성 스크립트
# 입력: books_100.csv
# 출력:
#  - desc_numeric.csv
#  - kpi_snapshot.csv
#  - summary_by_category.csv
#  - summary_multi_key.csv
#  - summary_by_month.csv
#  - summary_by_week.csv
#  - topn_category.csv

import pandas as pd

# 0) Load
df = pd.read_csv("books_100.csv")

# 컬럼 오타/누락 빠른 점검
print("columns:", list(df.columns))

# 1) 타입 표준화(최소)
df["price_gbp"] = pd.to_numeric(df.get("price_gbp"), errors="coerce")
df["rating"]    = pd.to_numeric(df.get("rating"), errors="coerce")
df["stock_qty"] = pd.to_numeric(df.get("stock_qty"), errors="coerce")

# 2) 시계열 컬럼(books 데이터에 원래 날짜가 없으므로 스크래핑 시점으로 부여)
df["scraped_at"] = pd.to_datetime("2025-01-01")
df["month"] = df["scraped_at"].dt.to_period("M").astype(str)
df["week"]  = df["scraped_at"].dt.to_period("W").astype(str)

# ----------------------------
# A) desc_numeric.csv
# ----------------------------
num = df.select_dtypes(include="number")
desc = num.describe()
desc.to_csv("71_desc_numeric.csv", encoding="utf-8-sig")

# ----------------------------
# B) kpi_snapshot.csv
# ----------------------------
kpi_snapshot = pd.DataFrame([{
    "rows": int(len(df)),
    "cols": int(df.shape[1]),
    "na_total": int(df.isna().sum().sum()),
    "na_rate_%": float(df.isna().mean().mean() * 100),
    "price_sum_gbp": float(df["price_gbp"].sum(skipna=True)),
    "price_median_gbp": float(df["price_gbp"].median(skipna=True)),
    "price_mean_gbp": float(df["price_gbp"].mean(skipna=True)),
    "rating_mean": float(df["rating"].mean(skipna=True)),
    "stock_sum": float(df["stock_qty"].sum(skipna=True)),
}])
kpi_snapshot.to_csv("72_kpi_snapshot.csv", index=False, encoding="utf-8-sig")

# ----------------------------
# C) summary_by_category.csv
# ----------------------------
summary_by_category = (
    df.groupby("category", dropna=False, observed=True)
      .agg(
          cnt=("title", "size"),
          price_sum=("price_gbp", "sum"),
          price_mean=("price_gbp", "mean"),
          price_median=("price_gbp", "median"),
          rating_mean=("rating", "mean"),
          stock_sum=("stock_qty", "sum"),
          na_rate_pct=("price_gbp", lambda s: float(s.isna().mean() * 100)),
      )
      .reset_index()
      .sort_values("cnt", ascending=False)
)
summary_by_category.to_csv("73_summary_by_category.csv", index=False, encoding="utf-8-sig")

# ----------------------------
# D) summary_multi_key.csv (category × month)
# ----------------------------
summary_multi_key = (
    df.groupby(["category", "month"], dropna=False, observed=True)
      .agg(
          cnt=("title", "size"),
          avg_price=("price_gbp", "mean"),
          avg_rating=("rating", "mean"),
          stock_sum=("stock_qty", "sum"),
      )
      .reset_index()
      .sort_values(["month", "cnt"], ascending=[True, False])
)
summary_multi_key.to_csv("74_summary_multi_key.csv", index=False, encoding="utf-8-sig")

# ----------------------------
# E) summary_by_month.csv, summary_by_week.csv
# ----------------------------
summary_by_month = (
    df.groupby("month", dropna=False, observed=True)
      .agg(
          cnt=("title", "size"),
          price_sum=("price_gbp", "sum"),
          price_mean=("price_gbp", "mean"),
          rating_mean=("rating", "mean"),
      )
      .reset_index()
      .sort_values("month")
)
summary_by_week = (
    df.groupby("week", dropna=False, observed=True)
      .agg(
          cnt=("title", "size"),
          price_sum=("price_gbp", "sum"),
          price_mean=("price_gbp", "mean"),
          rating_mean=("rating", "mean"),
      )
      .reset_index()
      .sort_values("week")
)
summary_by_month.to_csv("75_summary_by_month.csv", index=False, encoding="utf-8-sig")
summary_by_week.to_csv("76_summary_by_week.csv", index=False, encoding="utf-8-sig")

# ----------------------------
# F) topn_category.csv (Top-N by price_sum)
# ----------------------------
TOPN = 5
topn_category = summary_by_category.sort_values("price_sum", ascending=False).head(TOPN)
topn_category.to_csv("77_topn_category.csv", index=False, encoding="utf-8-sig")

# 99) 로그 출력(짧게)
print("saved:",
      "desc_numeric.csv, kpi_snapshot.csv, summary_by_category.csv, summary_multi_key.csv, "
      "summary_by_month.csv, summary_by_week.csv, topn_category.csv")

print("\n[kpi_snapshot]")
print(kpi_snapshot.to_string(index=False))
print("\n[topn_category]")
print(topn_category.to_string(index=False))
