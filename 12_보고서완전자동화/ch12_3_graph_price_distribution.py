# ch12_3_graph_price_distribution.py
# 12회차: 가격 분포 그래프(히스토그램) 생성
#
# 목적(강의자료 관점):
# - 보고서의 "가격 분포/쏠림/이상치" 근거 그림을 자동 생성합니다.
# - 12회차에서는 생성된 그래프를 API(vision) 입력으로도 같이 전달하여 Insight가 '그림 근거'까지 보게 합니다.
#
# 입력: books_100.csv
# 출력: fig/ch12_price_distribution.png

import os
import argparse
import pandas as pd
import matplotlib.pyplot as plt

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books_100.csv")
    ap.add_argument("--out", default="fig/ch12_price_distribution.png")
    args = ap.parse_args()

    ensure_dir(args.out)

    df = pd.read_csv(args.csv)
    price = pd.to_numeric(df["price_gbp"], errors="coerce").dropna()

    mean_v = float(price.mean())
    med_v = float(price.median())

    plt.figure()
    plt.hist(price, bins=12)
    plt.title("Book Price Distribution (GBP)")
    plt.xlabel("price_gbp")
    plt.ylabel("count")
    plt.axvline(mean_v, linestyle="--", linewidth=1, label=f"mean={mean_v:.2f}")
    plt.axvline(med_v, linestyle=":", linewidth=1, label=f"median={med_v:.2f}")
    plt.legend()

    plt.savefig(args.out, dpi=150, bbox_inches="tight")
    plt.close()
    print("OK saved:", args.out)

if __name__ == "__main__":
    main()


# python ch12_3_graph_price_distribution.py
