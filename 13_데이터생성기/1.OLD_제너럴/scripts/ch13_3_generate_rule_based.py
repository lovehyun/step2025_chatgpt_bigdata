# ch13_3_generate_rule_based.py
# 13회차: 규칙 기반 데이터 생성(단일 책임)

import os
import numpy as np
import pandas as pd
from ch13_1_define_schema import get_schema

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main(out_csv: str = "data/ch13_generated_rule_based.csv") -> None:
    s = get_schema()
    np.random.seed(s.seed)

    n = s.n_rows
    categories = np.random.choice(s.categories, size=n)

    price = np.random.uniform(s.min_price_gbp, s.max_price_gbp, size=n)
    high = np.isin(categories, ["Science", "Business", "History"])
    low  = np.isin(categories, ["Childrens", "Poetry"])

    price[high] *= np.random.uniform(1.10, 1.25, size=high.sum())
    price[low]  *= np.random.uniform(0.75, 0.90, size=low.sum())

    price = np.clip(price, s.min_price_gbp, s.max_price_gbp * 1.6)
    price = np.round(price, 2)

    rating = np.random.choice([1,2,3,4,5], size=n, p=[0.06,0.10,0.34,0.34,0.16])

    is_bestseller = np.random.choice([0,1], size=n, p=[0.9,0.1])
    stock = np.random.randint(0, 201, size=n)
    stock[is_bestseller == 1] = np.random.randint(0, 81, size=(is_bestseller==1).sum())

    df = pd.DataFrame({
        "book_id": np.arange(1, n+1),
        "category": categories,
        "price_gbp": price,
        "rating": rating,
        "stock_qty": stock,
        "is_bestseller": is_bestseller
    })

    ensure_dir(out_csv)
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    print("OK saved:", out_csv, "rows:", len(df))

if __name__ == "__main__":
    main()
