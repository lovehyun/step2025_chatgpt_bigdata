import pandas as pd
import matplotlib.pyplot as plt

# 데이터 로드
df = pd.read_csv("books_100.csv")

# 가격 컬럼 숫자형 변환
df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")

# 히스토그램
plt.figure()
plt.hist(df["price_gbp"].dropna(), bins=20)
plt.title("Price Distribution (GBP)")
plt.xlabel("Price (GBP)")
plt.ylabel("Count")

# 저장
plt.savefig("fig/price_distribution.png", dpi=150, bbox_inches="tight")
plt.close()
