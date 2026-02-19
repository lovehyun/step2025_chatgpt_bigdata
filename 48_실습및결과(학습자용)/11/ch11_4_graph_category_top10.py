# ch11_4_graph_category_top10.py
# 11회차: 카테고리 Top-10 그래프(막대) 생성
#
# 목적:
# - "가장 많이 등장하는 카테고리"를 한 눈에 보여줍니다.
#
# 입력: books_100.csv
# 출력: fig/ch11_category_top10.png

import os
import argparse
import pandas as pd
import matplotlib.pyplot as plt


def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books_100.csv")
    ap.add_argument("--out", default="fig/ch11_category_top10.png")
    ap.add_argument("--topn", type=int, default=10)
    args = ap.parse_args()

    ensure_dir(args.out)

    df = pd.read_csv(args.csv)
    vc = df["category"].fillna("Unknown").value_counts().head(args.topn)

    plt.figure()
    plt.bar(vc.index.astype(str), vc.values)
    plt.title(f"Top-{args.topn} Categories by Book Count")
    plt.xlabel("category")
    plt.ylabel("books")
    plt.xticks(rotation=45, ha="right")

    plt.savefig(args.out, dpi=150, bbox_inches="tight")
    plt.close()

    print("OK saved:", args.out)


if __name__ == "__main__":
    main()

# python ch11_4_graph_category_top10.py --csv books_100.csv --out fig/ch11_category_top10.png
