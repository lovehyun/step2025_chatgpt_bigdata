# ch13_4_generate_scenario.py
# 13회차: 시나리오 기반 데이터 생성(단일 책임)

import os
import numpy as np
import pandas as pd
from ch13_1_define_schema import get_schema

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main(in_csv: str = "data/ch13_generated_rule_based.csv",
         out_csv: str = "data/ch13_generated_scenario.csv") -> None:
    s = get_schema()
    np.random.seed(s.seed)

    df = pd.read_csv(in_csv)

    high_price = df["price_gbp"] >= 40
    df.loc[high_price, "rating"] = np.random.choice([3,4,5], size=high_price.sum(), p=[0.20,0.45,0.35])

    favored = ["Fiction","Fantasy","Romance","Mystery"]
    is_favored = df["category"].isin(favored)
    base = np.where(is_favored, 0.18, 0.07)
    df["is_bestseller"] = (np.random.rand(len(df)) < base).astype(int)

    bs = df["is_bestseller"] == 1
    df.loc[bs, "stock_qty"] = np.random.randint(0, 61, size=bs.sum())

    ensure_dir(out_csv)
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    print("OK saved:", out_csv, "rows:", len(df))

if __name__ == "__main__":
    main()
