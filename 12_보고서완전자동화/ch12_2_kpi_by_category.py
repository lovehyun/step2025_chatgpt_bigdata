# ch12_2_kpi_by_category.py
# 12회차(완전 자동화 파이프라인): 카테고리 집계 테이블 생성
#
# 목적(강의자료 관점):
# - "시장 주도 카테고리/Top-N/파레토"를 자동 보고서에 넣기 위해, 원본 데이터를 카테고리 단위로 집계합니다.
# - 12회차에서는 이 결과가 Insight 프롬프트에도 함께 들어가 '근거 기반' 문장을 만들게 됩니다.
#
# 입력: books_100.csv
# 출력: data/ch12_summary_by_category.csv
#
# 실행:
#   python ch12_2_kpi_by_category.py --csv books_100.csv --out data/ch12_summary_by_category.csv

import os
import argparse
import pandas as pd

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books_100.csv")
    ap.add_argument("--out", default="data/ch12_summary_by_category.csv")
    ap.add_argument("--high_rating", type=int, default=4)
    args = ap.parse_args()

    ensure_dir(args.out)
    df = pd.read_csv(args.csv)

    df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")
    df["rating"]    = pd.to_numeric(df["rating"], errors="coerce")
    df["is_high"] = (df["rating"] >= args.high_rating).astype(int)

    by_cat = (
        df.groupby("category", dropna=False)
          .agg(
              books=("title", "count"),
              avg_price_gbp=("price_gbp", "mean"),
              avg_rating=("rating", "mean"),
              high_ratio=("is_high", "mean"),
          )
          .reset_index()
    )
    by_cat["avg_price_gbp"] = by_cat["avg_price_gbp"].round(2)
    by_cat["avg_rating"] = by_cat["avg_rating"].round(2)
    by_cat["high_ratio"] = by_cat["high_ratio"].round(3)
    by_cat = by_cat.sort_values(["books", "avg_price_gbp"], ascending=[False, False])

    by_cat.to_csv(args.out, index=False, encoding="utf-8-sig")
    print("OK saved:", args.out)

if __name__ == "__main__":
    main()
