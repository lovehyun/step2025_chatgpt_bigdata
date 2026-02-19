# ch11_5_graph_rating_distribution.py
# 11회차: 평점 분포 그래프(막대) 생성
#
# 목적:
# - 타깃/품질 신호로 쓰이는 rating의 분포를 확인합니다.
#
# 입력: books_100.csv
# 출력: fig/ch11_rating_distribution.png

import os
import argparse
import pandas as pd
import matplotlib.pyplot as plt


def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books_100.csv")
    ap.add_argument("--out", default="fig/ch11_rating_distribution.png")
    args = ap.parse_args()

    ensure_dir(args.out)

    df = pd.read_csv(args.csv)
    rating = pd.to_numeric(df["rating"], errors="coerce").dropna().astype(int)
    vc = rating.value_counts().sort_index()

    plt.figure()
    plt.bar(vc.index.astype(str), vc.values)
    plt.title("Rating Distribution")
    plt.xlabel("rating")
    plt.ylabel("count")

    plt.savefig(args.out, dpi=150, bbox_inches="tight")
    plt.close()

    print("OK saved:", args.out)


if __name__ == "__main__":
    main()


# python ch11_5_graph_rating_distribution.py --csv books_100.csv --out fig/ch11_rating_distribution.png 
