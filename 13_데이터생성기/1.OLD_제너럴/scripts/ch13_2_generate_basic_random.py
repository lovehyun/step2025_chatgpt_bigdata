# ch13_2_generate_basic_random.py
# 13회차: 기본 랜덤 데이터 생성(단일 책임)

import os
import numpy as np
import pandas as pd
from ch13_1_define_schema import get_schema

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main(out_csv: str = "data/ch13_generated_raw.csv") -> None:
    s = get_schema()
    np.random.seed(s.seed)

    n = s.n_rows
    df = pd.DataFrame({
        "book_id": np.arange(1, n + 1),
        "category": np.random.choice(s.categories, size=n),
        "price_gbp": np.round(np.random.uniform(s.min_price_gbp, s.max_price_gbp, size=n), 2),
        "rating": np.random.randint(1, 6, size=n),
        "stock_qty": np.random.randint(0, 201, size=n),
        "is_bestseller": np.random.choice([0, 1], p=[0.9, 0.1], size=n),
    })

    ensure_dir(out_csv)
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    print("OK saved:", out_csv, "rows:", len(df))

if __name__ == "__main__":
    main()
