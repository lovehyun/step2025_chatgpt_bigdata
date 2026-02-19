# 오분류 샘플 추출: ch10_4_misclassified.py
# 강의안의 “확률이 높은데 틀린 케이스 TOP10” 그대로입니다.

import os, argparse
import pandas as pd

def ensure_dir(p): os.makedirs(p, exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred_csv", default="data/ch10_split/pred_test.csv")
    ap.add_argument("--out", default="report/misclassified_samples.csv")
    ap.add_argument("--topk", type=int, default=10)
    args = ap.parse_args()

    ensure_dir(os.path.dirname(args.out) or ".")

    df = pd.read_csv(args.pred_csv)
    mis = df[df["y_true"] != df["y_pred"]].copy()
    # “확신하고 틀린” 케이스를 보기 위해 p1 내림차순
    mis = mis.sort_values("p1", ascending=False).head(args.topk)

    mis.to_csv(args.out, index=False, encoding="utf-8-sig")
    print("OK saved:", args.out)
    print(mis.head(3))

if __name__ == "__main__":
    main()


# python ch10_4_misclassified.py --topk 10
