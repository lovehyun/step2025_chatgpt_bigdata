# 6_4_part1_outputs.py
import pandas as pd

df = pd.read_csv("books_100.csv")

# 0) 기본 정리(중복 제거)
df = df.drop_duplicates(subset=["title", "category", "price_gbp", "rating", "stock_qty"]).reset_index(drop=True)

# 1) na_summary.csv (열별 결측 개수)
na_summary = df.isna().sum().reset_index()
na_summary.columns = ["column", "na_count"]
na_summary.to_csv("51_na_summary.csv", index=False, encoding="utf-8-sig")

# 2) data_clean_step1.csv (결측 기본 처리 반영: 최소 규칙)
clean = df.copy()
clean["category"] = clean["category"].fillna("Unknown")
clean["rating"] = pd.to_numeric(clean["rating"], errors="coerce")
clean["price_gbp"] = pd.to_numeric(clean["price_gbp"], errors="coerce")
clean["stock_qty"] = pd.to_numeric(clean["stock_qty"], errors="coerce").fillna(0).astype(int)

# 가격/평점이 아예 없으면 분석 불가 → 제거(최소 룰)
clean = clean.dropna(subset=["price_gbp", "rating"]).reset_index(drop=True)
clean.to_csv("52_data_clean_step1.csv", index=False, encoding="utf-8-sig")

# 3) outliers_candidate.csv (이상치 후보: price_gbp IQR 기준)
q1 = clean["price_gbp"].quantile(0.25)
q3 = clean["price_gbp"].quantile(0.75)
iqr = q3 - q1
low = q1 - 1.5 * iqr
high = q3 + 1.5 * iqr

outliers = clean[(clean["price_gbp"] < low) | (clean["price_gbp"] > high)].copy()
outliers["outlier_rule"] = f"IQR(1.5): price_gbp < {low:.2f} or > {high:.2f}"
outliers.to_csv("53_outliers_candidate.csv", index=False, encoding="utf-8-sig")

# 4) data_profile.csv (한 장 요약)
profile = pd.DataFrame([{
    "rows": len(clean),
    "cols": clean.shape[1],
    "na_total": int(clean.isna().sum().sum()),
    "dup_title_count": int(clean.duplicated(subset=["title"]).sum()),
    "price_min_gbp": float(clean["price_gbp"].min()),
    "price_q1_gbp": float(q1),
    "price_median_gbp": float(clean["price_gbp"].median()),
    "price_q3_gbp": float(q3),
    "price_max_gbp": float(clean["price_gbp"].max()),
    "price_iqr_gbp": float(iqr),
    "outlier_low_gbp": float(low),
    "outlier_high_gbp": float(high),
    "outliers_cnt": int(len(outliers)),
    "price_mean_gbp": float(clean["price_gbp"].mean()),
    "rating_mean": float(clean["rating"].mean()),
    "stock_sum": int(clean["stock_qty"].sum()),
}])
profile.to_csv("54_data_profile.csv", index=False, encoding="utf-8-sig")

print("saved:",
      "51_data_clean_step1.csv, 52_na_summary.csv, 53_outliers_candidate.csv, 54_data_profile.csv")
print(profile.to_string(index=False))
print("outliers:", len(outliers))
