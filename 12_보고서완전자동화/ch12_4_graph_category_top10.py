# ch12_4_graph_category_top10.py
# 12회차: 카테고리 Top-10 그래프 생성
#
# 목적(강의자료 관점):
# - "어떤 카테고리가 시장을 주도?"를 1장으로 보여주는 대표 그림을 자동 생성합니다.
# - 12회차에서는 이 그래프도 API 입력(vision)으로 전달해 Insight 문장 생성의 근거로 사용합니다.
#
# 입력: data/ch12_summary_by_category.csv (집계 결과를 사용)
# 출력: fig/ch12_category_top10.png

import os
import argparse
import pandas as pd
import matplotlib.pyplot as plt

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default="data/ch12_summary_by_category.csv", help="카테고리 집계 CSV")
    ap.add_argument("--out", default="fig/ch12_category_top10.png")
    ap.add_argument("--topn", type=int, default=10)
    args = ap.parse_args()

    ensure_dir(args.out)

    df = pd.read_csv(args.summary)
    top = df.head(args.topn).copy()
    cats = top["category"].fillna("Unknown").astype(str).tolist()
    vals = top["books"].tolist()

    plt.figure()
    plt.bar(cats, vals)
    plt.title(f"Top-{args.topn} Categories by Book Count")
    plt.xlabel("category")
    plt.ylabel("books")
    plt.xticks(rotation=45, ha="right")
    plt.savefig(args.out, dpi=150, bbox_inches="tight")
    plt.close()
    print("OK saved:", args.out)

if __name__ == "__main__":
    main()


# python ch12_4_graph_category_top10.py
