# ch13_6_save_dataset.py
# 13회차: 최종 데이터셋 저장/정리(단일 책임)

import os
import pandas as pd

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main(in_csv: str = "data/ch13_generated_noisy.csv",
         out_csv: str = "data/ch13_generated_final.csv") -> None:
    df = pd.read_csv(in_csv)

    df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")
    df["stock_qty"] = pd.to_numeric(df["stock_qty"], errors="coerce")
    df["rating"]    = pd.to_numeric(df["rating"], errors="coerce")

    ensure_dir(out_csv)
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    print("OK saved:", out_csv, "rows:", len(df))

if __name__ == "__main__":
    main()
