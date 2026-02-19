import pandas as pd

df = pd.read_csv("books_100.csv")

kpi = {
    "n_rows": len(df),
    "n_titles": df["title"].nunique(),
    "price_mean": df["price_gbp"].mean(),
    "price_median": df["price_gbp"].median(),
    "price_min": df["price_gbp"].min(),
    "price_max": df["price_gbp"].max(),
    "rating_mean": df["rating"].mean(),
    "rating_median": df["rating"].median(),
}

sentences = [
    f"전체 데이터 행 수는 {kpi['n_rows']}건이다.",
    f"고유 도서 수는 {kpi['n_titles']}권이다.",
    f"도서 가격 평균은 {kpi['price_mean']:.2f} GBP이다.",
    f"도서 가격 중앙값은 {kpi['price_median']:.2f} GBP이다.",
    f"도서 가격 최소값은 {kpi['price_min']:.2f} GBP이다.",
    f"도서 가격 최대값은 {kpi['price_max']:.2f} GBP이다.",
    f"도서 평점 평균은 {kpi['rating_mean']:.2f}점이다.",
    f"도서 평점 중앙값은 {kpi['rating_median']:.2f}점이다.",
]

sentence_df = pd.DataFrame(
    {"kpi_sentence": sentences}
)

sentence_df.to_csv(
    "4_1_kpi_summary_sentence.csv",
    index=False,
    encoding="utf-8-sig"
)

print("KPI 요약 문장 생성 완료")
