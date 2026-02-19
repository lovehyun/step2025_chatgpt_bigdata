# 7_2_category_cnt_bar.py
# 카테고리별 책 수(cnt) 막대그래프 (데이터 분포/비중 확인)

import pandas as pd
import matplotlib.pyplot as plt

by_cat = pd.read_csv("73_summary_by_category.csv")
by_cat = by_cat.sort_values("cnt", ascending=False).head(10)

plt.figure()
plt.bar(by_cat["category"], by_cat["cnt"])
plt.title("Top10 Categories by Count")
plt.ylabel("Count")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("7_2_top10_category_count.png", dpi=150)
print("saved: 7_2_top10_category_count.png")
