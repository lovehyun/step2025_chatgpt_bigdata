# ch12_5_graph_rating_distribution.py
# 12회차: 평점 분포 그래프 생성
#
# 목적(강의자료 관점):
# - "평점이 특정 구간에 몰리나?"를 확인하는 근거 그림을 자동 생성합니다.
# - 12회차 Insight는 고평점 기준(rating>=4)의 타당성을 이 그래프에서 '확인'할 수 있습니다.
#
# 입력: books_100.csv
# 출력: fig/ch12_rating_distribution.png

import os
import argparse
import pandas as pd
import matplotlib.pyplot as plt

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books_100.csv")
    ap.add_argument("--out", default="fig/ch12_rating_distribution.png")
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


# python ch12_5_graph_rating_distribution.py
