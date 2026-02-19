# ch13_5_add_noise_bias.py
# 13회차: 노이즈/편향 주입(단일 책임)

import os
import numpy as np
import pandas as pd

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main(in_csv: str = "data/ch13_generated_scenario.csv",
         out_csv: str = "data/ch13_generated_noisy.csv",
         noise_rate: float = 0.01,
         seed: int = 42) -> None:
    np.random.seed(seed)
    df = pd.read_csv(in_csv)

    n = len(df)
    k = max(1, int(n * noise_rate))

    idx1 = np.random.choice(df.index, size=k, replace=False)
    df.loc[idx1, "price_gbp"] = (df.loc[idx1, "price_gbp"] * np.random.uniform(2.5, 6.0, size=k)).round(2)

    idx2 = np.random.choice(df.index, size=k, replace=False)
    df.loc[idx2, "category"] = np.nan

    idx3 = np.random.choice(df.index, size=max(1, k//2), replace=False)
    df.loc[idx3, "rating"] = np.random.choice([0, 6], size=len(idx3))

    ensure_dir(out_csv)
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    print("OK saved:", out_csv, "rows:", len(df))

if __name__ == "__main__":
    main()
