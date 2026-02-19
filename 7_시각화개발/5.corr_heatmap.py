# 1) 상관관계 히트맵 (가장 흔한 형태)
# 가능한 숫자 컬럼이 price_gbp, rating, stock_qty라서, 이 3개로 상관행렬 히트맵을 그릴 수 있습니다.
# 장점: 코드 짧음, “히트맵이 뭔지” 설명하기 좋음
# 단점: 변수 개수가 3개라 히트맵이 작음

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("books_100.csv")
df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
df["stock_qty"] = pd.to_numeric(df["stock_qty"], errors="coerce")

corr = df[["price_gbp","rating","stock_qty"]].corr()

plt.figure()
plt.imshow(corr.values)
plt.xticks(range(len(corr.columns)), corr.columns, rotation=45, ha="right")
plt.yticks(range(len(corr.index)), corr.index)
plt.colorbar()
plt.title("Correlation Heatmap")
plt.tight_layout()
plt.savefig("7_5_heatmap_corr.png", dpi=150)
print("saved: 7_5_heatmap_corr.png")
