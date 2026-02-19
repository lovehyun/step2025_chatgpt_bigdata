# ch13_3_add_noise_anomalies.py
# 13회차: 노이즈/이상치 주입(단일 책임)
#
# 목적:
# - 현실 데이터처럼 소량의 결측/이상치를 섞어, 이후 정제 실습에 활용합니다.
#
# 입력: data/ch13_purchases_raw.csv
# 출력: data/ch13_purchases_noisy.csv

import os
import argparse
import numpy as np
import pandas as pd

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in_csv", default="data/ch13_purchases_raw.csv")
    ap.add_argument("--out_csv", default="data/ch13_purchases_noisy.csv")
    ap.add_argument("--noise_rate", type=float, default=0.01)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    ensure_dir(args.out_csv)
    np.random.seed(args.seed)

    df = pd.read_csv(args.in_csv)
    n = len(df)
    k = max(1, int(n * args.noise_rate))

    idx1 = np.random.choice(df.index, size=k, replace=False)
    df.loc[idx1, "unit_price_gbp"] = (df.loc[idx1, "unit_price_gbp"] * np.random.uniform(2.5, 6.0, size=k)).round(2)
    df.loc[idx1, "amount_gbp"] = (df.loc[idx1, "unit_price_gbp"] * df.loc[idx1, "qty"]).round(2)

    idx2 = np.random.choice(df.index, size=k, replace=False)
    df.loc[idx2, "category"] = np.nan

    idx3 = np.random.choice(df.index, size=max(1, k//2), replace=False)
    df.loc[idx3, "hour"] = np.random.choice([-1, 24], size=len(idx3))

    df.to_csv(args.out_csv, index=False, encoding="utf-8-sig")
    print("OK saved:", args.out_csv)

if __name__ == "__main__":
    main()


# python ch13_3_add_noise_anomalies.py --in_csv data/ch13_purchases_raw.csv --out_csv data/ch13_purchases_noisy.csv --noise_rate 0.01
