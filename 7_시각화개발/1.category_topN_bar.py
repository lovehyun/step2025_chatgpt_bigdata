# 7_1_category_topN_bar.py
# 카테고리별 가격 합 Top5 막대그래프 (보고서 느낌 가장 강함)

import pandas as pd
import matplotlib.pyplot as plt

topn = pd.read_csv("77_topn_category.csv")  # price_sum 기준 Top5
topn = topn.sort_values("price_sum", ascending=True)  # 가로막대 예쁘게

plt.figure()
plt.barh(topn["category"], topn["price_sum"])
plt.title("Top5 Categories by Total Price (GBP)")
plt.xlabel("Total Price (GBP)")
plt.tight_layout()
plt.savefig("7_1_top5_category_price_sum.png", dpi=150)
print("saved: 7_1_top5_category_price_sum.png")
