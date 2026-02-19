import pandas as pd

df = pd.read_csv("books.csv")

# 안전 변환 (이미 맞지만 실습용)
df["price"] = pd.to_numeric(df["price"], errors="coerce")
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")


print('--- KPI: price bin ---')
# KPI 3: 가격 구간(price_bin)별 KPI (카테고리 없을 때 가장 좋은 대체)
# pd.cut은 기존 price로부터 파생이므로 "있는 데이터만" 조건에 부합합니다.

df["price_bin"] = pd.cut(
    df["price"],
    bins=[0, 10, 20, 40, 1000],
    include_lowest=True
)

kpi_by_pricebin = (
    df.groupby("price_bin", dropna=False, observed=True)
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
