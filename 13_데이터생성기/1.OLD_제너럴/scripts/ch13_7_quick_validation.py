# ch13_7_quick_validation.py
# 13회차: 빠른 검증 시각화(단일 책임)

import os
import pandas as pd
import matplotlib.pyplot as plt

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main(in_csv: str = "data/ch13_generated_final.csv",
         fig_dir: str = "fig") -> None:
    ensure_dir(os.path.join(fig_dir, "dummy.txt"))

    df = pd.read_csv(in_csv)

    price = pd.to_numeric(df["price_gbp"], errors="coerce").dropna()
    plt.figure()
    plt.hist(price, bins=30)
    plt.title("Price Distribution (GBP)")
    plt.xlabel("price_gbp")
    plt.ylabel("count")
    out1 = os.path.join(fig_dir, "ch13_price_distribution.png")
    plt.savefig(out1, dpi=150, bbox_inches="tight")
    plt.close()

    rating = pd.to_numeric(df["rating"], errors="coerce").dropna()
    vc = rating.value_counts().sort_index()
    plt.figure()
    plt.bar(vc.index.astype(int).astype(str), vc.values)
    plt.title("Rating Distribution")
    plt.xlabel("rating")
    plt.ylabel("count")
    out2 = os.path.join(fig_dir, "ch13_rating_distribution.png")
    plt.savefig(out2, dpi=150, bbox_inches="tight")
    plt.close()

    print("OK saved:", out1)
    print("OK saved:", out2)

if __name__ == "__main__":
    main()
