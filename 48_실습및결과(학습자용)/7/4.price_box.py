import os, pandas as pd, matplotlib.pyplot as plt

os.makedirs("fig", exist_ok=True)
s = pd.read_csv("3_2_price_desc.csv").set_index("metric")["value"]
q1, med, q3, mn, mx = s["25%"], s["50%"], s["75%"], s["min"], s["max"]
iqr = q3 - q1; lo, hi = q1 - 1.5*iqr, q3 + 1.5*iqr
fliers = [v for v in (mn, mx) if (v < lo) or (v > hi)]
stats = [dict(label="price", q1=q1, med=med, q3=q3, whislo=max(mn, lo), whishi=min(mx, hi), fliers=fliers)]

fig, ax = plt.subplots(figsize=(6, 4))
ax.bxp(stats, showfliers=True)
ax.set_title("Price distribution & outlier check (IQR rule)")
ax.set_xlabel("price"); ax.set_ylabel("GBP")

plt.savefig("fig/price_box_outliers.png", dpi=150, bbox_inches="tight")
plt.close()
