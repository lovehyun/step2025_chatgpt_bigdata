# ch13_2_generate_purchases.py
# 13회차: "도서 구매일자(시간대/요일 패턴)" 시계열 데이터 생성(단일 책임)
#
# 목적:
# - 무작위가 아니라, 요일/시간대 특성을 '의도적으로' 가진 구매 데이터를 생성합니다.
# - 이후 시각화/분석에 바로 투입 가능한 형태로 저장합니다.
#
# 출력: data/ch13_purchases_raw.csv

import os
import argparse
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from ch13_1_config import GenConfig, default_categories, hour_weights_for_weekday

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def daterange(start: datetime, end: datetime):
    cur = start
    while cur <= end:
        yield cur
        cur += timedelta(days=1)

def pick_date_weighted(start: datetime, end: datetime) -> datetime:
    days = list(daterange(start, end))
    n = len(days)
    x = np.linspace(-1, 1, n)
    w = 1.0 + 0.25 * (np.abs(x))  # 월초/월말 약한 집중
    idx = int(np.random.choice(np.arange(n), p=w / w.sum()))
    return days[idx]

def generate(cfg: GenConfig) -> pd.DataFrame:
    random.seed(cfg.seed)
    np.random.seed(cfg.seed)

    if cfg.categories is None:
        cfg.categories = default_categories()

    start = datetime.strptime(cfg.start_date, "%Y-%m-%d")
    end   = datetime.strptime(cfg.end_date, "%Y-%m-%d")

    rows = []
    for i in range(cfg.n_orders):
        d = pick_date_weighted(start, end)
        wd = d.weekday()

        hour_weights = hour_weights_for_weekday(wd)
        hour = int(np.random.choice(np.arange(24), p=np.array(hour_weights) / np.sum(hour_weights)))
        minute = int(np.random.randint(0, 60))
        second = int(np.random.randint(0, 60))
        purchased_at = d.replace(hour=hour, minute=minute, second=second)

        cat_weights = []
        for c in cfg.categories:
            if c in ("Fiction", "Nonfiction", "Travel", "Fantasy", "Mystery", "Romance"):
                cat_weights.append(1.6)
            else:
                cat_weights.append(1.0)
        category = random.choices(cfg.categories, weights=cat_weights, k=1)[0]

        base_price = random.uniform(cfg.min_price, cfg.max_price)
        if category in ("Academic", "Science", "Business"):
            base_price *= 1.15
        if category in ("Poetry", "Childrens"):
            base_price *= 0.85
        price_gbp = round(max(cfg.min_price, min(cfg.max_price * 1.6, base_price)), 2)

        qty = int(random.choices([1, 2, 3], weights=[0.84, 0.13, 0.03], k=1)[0])
        amount_gbp = round(price_gbp * qty, 2)

        user_id = int(random.randint(1, 600))
        item_id = int(random.randint(1, 2000))

        rows.append({
            "order_id": i + 1,
            "user_id": user_id,
            "item_id": item_id,
            "category": category,
            "unit_price_gbp": price_gbp,
            "qty": qty,
            "amount_gbp": amount_gbp,
            "purchased_at": purchased_at.strftime("%Y-%m-%d %H:%M:%S"),
            "weekday": wd,  # 0=월..6=일
            "hour": hour,   # 0..23
        })

    return pd.DataFrame(rows)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n_orders", type=int, default=5000)
    ap.add_argument("--start", default="2025-01-01")
    ap.add_argument("--end", default="2025-01-31")
    ap.add_argument("--out", default="data/ch13_purchases_raw.csv")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    ensure_dir(args.out)

    cfg = GenConfig(
        n_orders=args.n_orders,
        start_date=args.start,
        end_date=args.end,
        seed=args.seed,
    )

    df = generate(cfg)
    df.to_csv(args.out, index=False, encoding="utf-8-sig")
    print("OK saved:", args.out)
    print("rows:", len(df))

if __name__ == "__main__":
    main()


# python ch13_2_generate_purchases.py --n_orders 5000 --start 2025-01-01 --end 2025-01-31
