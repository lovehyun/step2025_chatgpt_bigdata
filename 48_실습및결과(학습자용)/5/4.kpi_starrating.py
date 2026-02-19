import pandas as pd

df = pd.read_csv("books.csv")

# 안전 변환 (이미 맞지만 실습용)
df["price"] = pd.to_numeric(df["price"], errors="coerce")
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

print('--- KPI: star rating ---')
# 2: 별점(rating)별 KPI (가장 "KPI스럽게" 나옵니다)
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
