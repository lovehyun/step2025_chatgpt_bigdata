import pandas as pd
import matplotlib.pyplot as plt

# 데이터 로드
df = pd.read_csv("books_100.csv")

# 카테고리 상위 10개 집계
top10 = df["category"].value_counts().head(10)

# 막대 그래프
plt.figure()
plt.barh(top10.index[::-1], top10.values[::-1])
plt.title("Top 10 Categories by Frequency")
plt.xlabel("Count")
plt.ylabel("Category")

# 저장
plt.savefig("fig/category_top10.png", dpi=150, bbox_inches="tight")
plt.close()
