# ch11_2_kpi_by_category.py
# 11회차(시각화/보고서 레이아웃 준비): 카테고리 집계 테이블 생성
#
# 목적(강의자료 관점):
# - "무엇이 시장을 주도하는가?"(카테고리 분포/Top-N/파레토)를 그리기 위한 '근거 테이블'을 만듭니다.
# - 그래프는 원본(raw)에서 바로 그려도 되지만, 수업에서는 "집계 → 시각화" 순서를 고정해
#   재현성과 설명력을 확보하는 것이 목표입니다.
#
# 입력: books_100.csv
# 출력: data/ch11_summary_by_category.csv
#
# 참고: KPI는? 카테고리별로 아래 4가지가 핵심KPI
# 1. books
#   - 의미: 해당 카테고리에 속한 도서 수
#   - 질문에 대응 → “어떤 카테고리가 시장을 주도하고 있는가?”
#   - 활용: 막대그래프, Top-N, 파레토 차트(누적 비중)
# 2. avg_price_gbp
#   - 의미: 카테고리 평균 가격
#   - 질문에 대응 → “물량 중심인가, 고가 중심 카테고리인가?”
#   - 활용: 책 수는 적지만 평균가가 높은 카테고리 식별, 프리미엄/대중 시장 구분
# 3. avg_rating
#   - 의미: 카테고리 평균 평점
#   - 질문에 대응 → “품질(평점) 관점에서 강한 카테고리는?”
#   - 활용: 가격 대비 만족도 해석, 고평점 시장 포지션 설명
# 4. high_ratio
#   - 의미: 고평점 도서 비율 (기본: rating ≥ 4)
#   - 질문에 대응 → “이 카테고리는 성공 확률이 높은가?”
#   - 활용: 평균 평점보다 더 실무적인 KPI, “실패작이 섞이지 않는 안정적인 시장” 판단
#
# 실행:
#   python ch11_2_kpi_by_category.py --csv books_100.csv --out data/ch11_summary_by_category.csv

import os
import argparse
import pandas as pd


def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books_100.csv")
    ap.add_argument("--out", default="data/ch11_summary_by_category.csv")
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

    # 기본 정렬: 등장 수(books) 우선 → 평균가격 보조
    by_cat = by_cat.sort_values(["books", "avg_price_gbp"], ascending=[False, False])

    by_cat.to_csv(args.out, index=False, encoding="utf-8-sig")
    print("OK saved:", args.out)


if __name__ == "__main__":
    main()
