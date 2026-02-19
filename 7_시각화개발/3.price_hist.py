# 7_3_price_hist.py
# 가격 분포 히스토그램 (EDA 느낌, 제일 기본)

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("books_100.csv")
df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")

plt.figure()
plt.hist(df["price_gbp"].dropna(), bins=12)
plt.title("Price Distribution (GBP)")
plt.xlabel("Price (GBP)")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig("7_3_price_hist.png", dpi=150)
print("saved: 7_3_price_hist.png")
