import pandas as pd

df = pd.read_csv("books.csv")

# 안전 변환 (이미 맞지만 실습용)
df["price"] = pd.to_numeric(df["price"], errors="coerce")
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

kpi_overall = pd.DataFrame([{
    "n_rows": len(df),
    "n_titles": df["title"].nunique(),
    "price_mean": df["price"].mean(),
    "price_median": df["price"].median(),
    "price_min": df["price"].min(),
    "price_max": df["price"].max(),
    "rating_mean": df["rating"].mean(),
    "rating_median": df["rating"].median(),
    "null_total": int(df.isna().sum().sum()),
}])

print(kpi_overall.to_string(index=False))


print('--- KPI: star rating ---')
# 2: 별점(rating)별 KPI (가장 “KPI스럽게” 나옵니다)
# 별점별 도서 수(cnt)
# 별점별 평균 가격(avg_price)
# 별점별 가격 중앙값(median_price)
# 별점별 비중(share)

kpi_by_rating = (
    df.groupby("rating")
      .agg(
          cnt=("title", "size"),
          avg_price=("price", "mean"),
          median_price=("price", "median"),
          min_price=("price", "min"),
          max_price=("price", "max"),
      )
      .reset_index()
)

kpi_by_rating["share"] = (kpi_by_rating["cnt"] / len(df)).round(4)

print(kpi_by_rating.sort_values("rating").to_string(index=False))


print('--- KPI: price bin ---')
# KPI 3: 가격 구간(price_bin)별 KPI (카테고리 없을 때 가장 좋은 대체)
# pd.cut은 기존 price로부터 파생이므로 “있는 데이터만” 조건에 부합합니다.

df["price_bin"] = pd.cut(
    df["price"],
    bins=[0, 10, 20, 40, 1000],
    include_lowest=True
)

kpi_by_pricebin = (
    df.groupby("price_bin", dropna=False)
    # df.groupby("price_bin", dropna=False, observed=True)   # <- 추가 (관측된 값이 있는 경우만 출력)
      .agg(
          cnt=("title", "size"),
          avg_price=("price", "mean"),
          median_price=("price", "median"),
          avg_rating=("rating", "mean"),
      )
      .reset_index()
)

kpi_by_pricebin["share"] = (kpi_by_pricebin["cnt"] / len(df)).round(4)

print(kpi_by_pricebin.to_string(index=False))
