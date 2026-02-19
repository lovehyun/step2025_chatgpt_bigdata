import pandas as pd
import matplotlib.pyplot as plt

# 데이터 로드
df = pd.read_csv("books_100.csv")

# 평점 컬럼 숫자형 변환
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

# 평점별 개수 집계
rating_counts = df["rating"].value_counts().sort_index()

# 막대 그래프
plt.figure()
plt.bar(rating_counts.index.astype(str), rating_counts.values)
plt.title("Rating Distribution")
plt.xlabel("Rating")
plt.ylabel("Count")

# 저장
plt.savefig("fig/rating_distribution.png", dpi=150, bbox_inches="tight")
plt.close()
