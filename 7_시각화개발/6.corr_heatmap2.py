# 2) “카테고리 × 평점” 평균가격 히트맵 (수업용으로 더 재밌음)
# 이건 표를 피벗으로 만든 다음 히트맵으로 찍는 방식입니다.
# 행: category
# 열: rating(1~5)
# 값: avg_price (또는 cnt)
# 장점: “다중 키 요약 → 피벗 → 히트맵” 흐름을 보여주기 좋음
# 단점: 카테고리가 많으면 보기 복잡 → Top N만 자르는 게 좋음

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("books_100.csv")
df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

# 카테고리 상위 10개만(표가 너무 커지는 것 방지)
top_cat = df["category"].value_counts().head(10).index
d = df[df["category"].isin(top_cat)].copy()

pivot = d.pivot_table(index="category", columns="rating", values="price_gbp", aggfunc="mean")

plt.figure()
plt.imshow(pivot.fillna(0).values)
plt.xticks(range(len(pivot.columns)), [str(int(c)) for c in pivot.columns])
plt.yticks(range(len(pivot.index)), pivot.index)
plt.colorbar()
plt.title("Avg Price Heatmap: Category x Rating (GBP)")
plt.xlabel("Rating")
plt.ylabel("Category")
plt.tight_layout()
plt.savefig("7_6_heatmap_category_rating_avgprice.png", dpi=150)
print("saved: 7_6_heatmap_category_rating_avgprice.png")

# 해석
# 수업에서 이렇게 말하면 아주 좋음
# 한 문장 설명
# “이 히트맵은 카테고리와 별점 조합별로 책의 평균 가격이 어떻게 달라지는지를 보여줍니다.”
# 핵심 포인트
# “별점이 높다고 항상 비싼 건 아니고,
# 카테고리에 따라 가격이 몰리는 별점 구간이 다릅니다.”

# 같은 카테고리 안에서도 별점에 따라 평균 가격 차이 존재
# 예시:
# Fiction
# 평점 1, 3 구간에서 평균 가격이 상대적으로 높음
# 평점 2, 4 구간은 매우 낮음(또는 데이터 없음)
# Poetry
# 평점 3에서 평균 가격이 가장 높음
# 평점 5는 거의 없음(어두운 색)
# 👉 별점이 높다고 항상 가격이 높은 패턴은 아님
