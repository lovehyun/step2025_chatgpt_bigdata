# ch11_1_kpi_snapshot.py
# 11회차(시각화/보고서 레이아웃 준비): KPI 스냅샷 1장 생성
#
# 목적(강의자료 관점):
# - "보고서 KPI 3줄"에 들어갈 핵심 숫자 3~6개를 '고정된 형태'로 뽑아내기 위한 단계입니다.
# - 이후 그래프(차트)는 이 KPI를 "근거"로 삼고, 보고서 레이아웃(MD)에서 그대로 끼워 넣습니다.
#
# kpi_total_books: 전체 도서 수(표본 크기)
# kpi_avg_price_gbp: 평균 가격(£)
# kpi_median_price_gbp: 중앙값 가격(£) → 이상치 영향 줄인 “대표 가격”
# kpi_avg_rating: 평균 평점
# kpi_high_rating_ratio: 고평점 비율(기본 기준: rating ≥ 4) - 예: 0.37이면 “37%가 고평점”
# kpi_out_of_stock_count: 재고 0 이하(품절) 개수
# kpi_top_category: 가장 많이 등장한 카테고리(최빈 카테고리)
# kpi_top_category_count: 그 카테고리의 개수
#
# 입력: books_100.csv (books-to-scrape 수집 데이터)
# 출력: data/ch11_kpi_snapshot.csv
#
# 실행:
#   python ch11_1_kpi_snapshot.py --csv books_100.csv --out data/ch11_kpi_snapshot.csv

import os
import argparse
import pandas as pd


def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books_100.csv", help="입력 CSV")
    ap.add_argument("--out", default="data/ch11_kpi_snapshot.csv", help="KPI 스냅샷 CSV 출력")
    ap.add_argument("--high_rating", type=int, default=4, help="고평점 기준 (rating >= N)")
    args = ap.parse_args()

    ensure_dir(args.out)

    df = pd.read_csv(args.csv)

    # 타입 표준화(안전)
    df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")
    df["rating"]    = pd.to_numeric(df["rating"], errors="coerce")
    df["stock_qty"] = pd.to_numeric(df["stock_qty"], errors="coerce")

    df["is_high"] = (df["rating"] >= args.high_rating).astype(int)

    total = int(len(df))
    avg_price = float(df["price_gbp"].mean())
    med_price = float(df["price_gbp"].median())
    avg_rating = float(df["rating"].mean())
    high_ratio = float(df["is_high"].mean())  # 0~1
    out_of_stock = int((df["stock_qty"] <= 0).sum())

    # 가장 많이 등장하는 카테고리(보고서에 "시장 주도 카테고리" 한 줄로 쓰기 좋음)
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
