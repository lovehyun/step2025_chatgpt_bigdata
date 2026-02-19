# 7_4_price_by_rating_box.py
# 별점별 가격 분포 박스플롯 (그룹 비교 시각화 핵심)

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("books_100.csv")
df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

groups = []
labels = []
for r in sorted(df["rating"].dropna().unique()):
    groups.append(df.loc[df["rating"] == r, "price_gbp"].dropna().values)
    labels.append(str(int(r)))

plt.figure()
plt.boxplot(groups, labels=labels)
plt.title("Price by Rating (Boxplot)")
plt.xlabel("Rating")
plt.ylabel("Price (GBP)")
plt.tight_layout()
plt.savefig("7_4_price_by_rating_box.png", dpi=150)
print("saved: 7_4_price_by_rating_box.png")
