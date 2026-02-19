# ch12_1_kpi_snapshot.py
# 12회차(완전 자동화 파이프라인): KPI 스냅샷 생성
#
# 목적(강의자료 관점):
# - 11회차에서 만들었던 "보고서 상단 KPI 3줄"을 12회차에서도 동일 포맷으로 재생성합니다.
# - 12회차에서는 이 KPI가 (1) 보고서 채우기, (2) Insight 생성 프롬프트의 '근거 데이터'로 재사용됩니다.
#
# 입력: books_100.csv
# 출력: data/ch12_kpi_snapshot.csv

import os
import argparse
import pandas as pd

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books_100.csv", help="입력 CSV")
    ap.add_argument("--out", default="data/ch12_kpi_snapshot.csv", help="KPI 스냅샷 CSV 출력")
    ap.add_argument("--high_rating", type=int, default=4, help="고평점 기준 (rating >= N)")
    args = ap.parse_args()

    ensure_dir(args.out)
    df = pd.read_csv(args.csv)

    # 타입 표준화
    df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")
    df["rating"]    = pd.to_numeric(df["rating"], errors="coerce")
    df["stock_qty"] = pd.to_numeric(df["stock_qty"], errors="coerce")

    df["is_high"] = (df["rating"] >= args.high_rating).astype(int)

    total = int(len(df))
    avg_price = float(df["price_gbp"].mean())
    med_price = float(df["price_gbp"].median())
    avg_rating = float(df["rating"].mean())
    high_ratio = float(df["is_high"].mean())
    out_of_stock = int((df["stock_qty"] <= 0).sum())

    vc = df["category"].fillna("Unknown").value_counts()
    top_cat_name = str(vc.index[0]) if len(vc) else "Unknown"
    top_cat_count = int(vc.iloc[0]) if len(vc) else 0

    out_df = pd.DataFrame([{
        "kpi_total_books": total,
        "kpi_avg_price_gbp": round(avg_price, 2),
        "kpi_median_price_gbp": round(med_price, 2),
        "kpi_avg_rating": round(avg_rating, 2),
        "kpi_high_rating_ratio": round(high_ratio, 3),
        "kpi_out_of_stock_count": out_of_stock,
        "kpi_top_category": top_cat_name,
        "kpi_top_category_count": top_cat_count,
    }])

    out_df.to_csv(args.out, index=False, encoding="utf-8-sig")
    print("OK saved:", args.out)

if __name__ == "__main__":
    main()


# python ch12_1_kpi_snapshot.py --csv books_100.csv --out data/ch12_kpi_snapshot.csv
