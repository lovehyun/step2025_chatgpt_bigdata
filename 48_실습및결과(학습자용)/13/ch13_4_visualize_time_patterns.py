# ch13_4_visualize_time_patterns.py
# 13회차: 구매 시계열(요일/시간대) 패턴 시각화(단일 책임)
#
# 목적:
# - 생성기가 의도한 패턴(주말/저녁 피크)이 실제로 만들어졌는지 검증합니다.
# - 시계열(일자별) + 주기성(요일x시간 히트맵) 형태로 확인합니다.
#
# 입력: data/ch13_purchases_raw.csv (또는 noisy)
# 출력: fig/ 아래 PNG 3장

import os
import argparse
import pandas as pd
import matplotlib.pyplot as plt

from ch13_1_config import WEEKDAY_NAMES_KR

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="data/ch13_purchases_raw.csv")
    ap.add_argument("--fig_dir", default="fig")
    args = ap.parse_args()

    ensure_dir(os.path.join(args.fig_dir, "dummy.txt"))

    df = pd.read_csv(args.csv)
    df["purchased_at"] = pd.to_datetime(df["purchased_at"], errors="coerce")

    # (1) 일자별 주문 건수(시계열)
    daily = df.groupby(df["purchased_at"].dt.date)["order_id"].count().reset_index()
    plt.figure()
    plt.plot(daily["purchased_at"], daily["order_id"])
    plt.title("Orders by Day")
    plt.xlabel("date")
    plt.ylabel("orders")
    out1 = os.path.join(args.fig_dir, "ch13_orders_by_day.png")
    plt.savefig(out1, dpi=150, bbox_inches="tight")
    plt.close()

    # (2) 시간대별 주문 건수
    hour = pd.to_numeric(df["hour"], errors="coerce")
    hour = hour[(hour >= 0) & (hour <= 23)]
    vc = hour.value_counts().sort_index()
    plt.figure()
    plt.bar(vc.index.astype(int).astype(str), vc.values)
    plt.title("Orders by Hour")
    plt.xlabel("hour")
    plt.ylabel("orders")
    out2 = os.path.join(args.fig_dir, "ch13_orders_by_hour.png")
    plt.savefig(out2, dpi=150, bbox_inches="tight")
    plt.close()

    # (3) 요일 x 시간 히트맵
    df2 = df.copy()
    df2["weekday"] = pd.to_numeric(df2["weekday"], errors="coerce")
    df2["hour"] = pd.to_numeric(df2["hour"], errors="coerce")
    df2 = df2[(df2["weekday"] >= 0) & (df2["weekday"] <= 6) & (df2["hour"] >= 0) & (df2["hour"] <= 23)]

    pivot = (
        df2.groupby(["weekday", "hour"])["order_id"].count()
           .unstack(fill_value=0)
           .reindex(index=range(7), columns=range(24), fill_value=0)
    )

    plt.figure()
    plt.imshow(pivot.values, aspect="auto")
    plt.title("Heatmap: Orders by Weekday x Hour")
    plt.xlabel("hour")
    plt.ylabel("weekday")
    plt.yticks(range(7), WEEKDAY_NAMES_KR)
    plt.xticks(range(0, 24, 2), [str(h) for h in range(0, 24, 2)])
    plt.colorbar(label="orders")
    out3 = os.path.join(args.fig_dir, "ch13_heatmap_weekday_hour.png")
    plt.savefig(out3, dpi=150, bbox_inches="tight")
    plt.close()

    # (4) 가격 박스플롯(이상치/노이즈 영향 확인)
    price = pd.to_numeric(df["unit_price_gbp"], errors="coerce").dropna()
    plt.figure()
    plt.boxplot(price, showfliers=True)
    plt.title("Boxplot: Unit Price (GBP)")
    plt.ylabel("unit_price_gbp")
    out4 = os.path.join(args.fig_dir, "ch13_boxplot_unit_price.png")
    plt.savefig(out4, dpi=150, bbox_inches="tight")
    plt.close()


    print("OK saved:", out1)
    print("OK saved:", out2)
    print("OK saved:", out3)
    print("OK saved:", out4)

if __name__ == "__main__":
    main()


# python ch13_4_visualize_time_patterns.py --csv data/ch13_purchases_raw.csv --fig_dir fig
