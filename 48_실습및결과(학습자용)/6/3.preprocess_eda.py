import pandas as pd

# =========================
# 1. 데이터 로드
# =========================
df = pd.read_csv("books_100.csv")
df.to_csv("1_raw_books.csv", index=False, encoding="utf-8-sig")

# =========================
# 2. 전처리
# =========================
# 2-1. 결측치 요약
missing_summary = df.isna().sum().reset_index()
missing_summary.columns = ["column", "missing_cnt"]
missing_summary.to_csv(
    "2_1_missing_summary.csv", index=False, encoding="utf-8-sig"
)

# 2-2. 타입 정리 (방어적 처리)
df["rating"] = df["rating"].astype(int)
df["stock_qty"] = df["stock_qty"].astype(int)

df.to_csv("2_2_clean_books.csv", index=False, encoding="utf-8-sig")

# =========================
# 3. EDA / 지표 산출
# =========================

# 3-1. 전체 데이터 요약 KPI
global_summary = pd.DataFrame([{
    "n_rows": len(df),
    "n_titles": df["title"].nunique(),
    "price_mean": df["price_gbp"].mean(),
    "price_median": df["price_gbp"].median(),
    "price_min": df["price_gbp"].min(),
    "price_max": df["price_gbp"].max(),
    "rating_mean": df["rating"].mean(),
    "rating_median": df["rating"].median(),
}])
global_summary.to_csv(
    "3_1_global_summary.csv", index=False, encoding="utf-8-sig"
)

# 3-2. 가격 분포
price_desc = df["price_gbp"].describe().reset_index()
price_desc.columns = ["metric", "value"]
price_desc.to_csv(
    "3_2_price_desc.csv", index=False, encoding="utf-8-sig"
)

# 3-3. 평점 분포
rating_dist = (
    df["rating"]
    .value_counts()
    .sort_index()
    .reset_index()
)
rating_dist.columns = ["rating", "count"]
rating_dist.to_csv(
    "3_3_rating_dist.csv", index=False, encoding="utf-8-sig"
)

# 3-4. 카테고리 분포
category_dist = (
    df["category"]
    .value_counts()
    .reset_index()
)
category_dist.columns = ["category", "count"]
category_dist.to_csv(
    "3_4_category_dist.csv", index=False, encoding="utf-8-sig"
)

# 3-5. 재고 분포
stock_desc = df["stock_qty"].describe().reset_index()
stock_desc.columns = ["metric", "value"]
stock_desc.to_csv(
    "3_5_stock_desc.csv", index=False, encoding="utf-8-sig"
)

print("전체 파이프라인 처리 완료")
print(f"총 rows: {len(df)}")
