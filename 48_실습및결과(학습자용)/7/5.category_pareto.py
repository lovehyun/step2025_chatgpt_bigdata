import os
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("fig", exist_ok=True)

df = pd.read_csv("3_4_category_dist.csv")

# 컬럼 자동 추정: (category 컬럼, count/빈도 컬럼)
cat_col = next((c for c in df.columns if "cat" in c.lower()), df.columns[0])
cnt_col = next((c for c in df.columns if c.lower() in ["count","cnt","n","freq","frequency","value","books"]), df.columns[-1])

d = df[[cat_col, cnt_col]].copy()
d[cnt_col] = pd.to_numeric(d[cnt_col], errors="coerce").fillna(0)
d = d.sort_values(cnt_col, ascending=False).reset_index(drop=True)

d["cum_count"] = d[cnt_col].cumsum()
total = d[cnt_col].sum() if d[cnt_col].sum() != 0 else 1
d["cum_pct"] = d["cum_count"] / total * 100

fig, ax1 = plt.subplots(figsize=(10, 5))
ax1.bar(d[cat_col], d[cnt_col])
ax1.set_title("Pareto Chart: Category dominance (count + cumulative %)")
ax1.set_xlabel("Category")
ax1.set_ylabel("Count")
ax1.tick_params(axis="x", rotation=60)

ax2 = ax1.twinx()
ax2.plot(d[cat_col], d["cum_pct"], marker="o")
ax2.set_ylabel("Cumulative %")
ax2.set_ylim(0, 105)
ax2.axhline(80, linestyle="--")  # 80% 기준선(파레토 관점)

plt.savefig("fig/category_pareto.png", dpi=150, bbox_inches="tight")
plt.close()
