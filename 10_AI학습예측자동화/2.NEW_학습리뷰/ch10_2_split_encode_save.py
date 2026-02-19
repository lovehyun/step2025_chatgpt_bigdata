# (챕터10-2) 인코딩·분할·저장: ch10_2_split_encode_save.py
# 강의안 그대로: 원-핫 인코딩 → train/test 분할 → 파일 저장

# ch10_2_split_encode_save.py
import os, argparse
import pandas as pd
from sklearn.model_selection import train_test_split

def ensure_dir(p): os.makedirs(p, exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="data/ch10_dataset.csv")
    ap.add_argument("--out_dir", default="data/ch10_split")
    ap.add_argument("--test_size", type=float, default=0.2)
    ap.add_argument("--random_state", type=int, default=42)
    args = ap.parse_args()

    ensure_dir(args.out_dir)

    df = pd.read_csv(args.csv)

    y = df["is_high"].astype(int)
    X = df.drop(columns=["is_high"])

    # 원-핫 인코딩 (category, genre_gpt 같은 범주형 자동 처리)
    X_enc = pd.get_dummies(X, drop_first=True)

    X_tr, X_te, y_tr, y_te = train_test_split(
        X_enc, y,
        test_size=args.test_size,
        random_state=args.random_state
    )

    X_tr.to_csv(os.path.join(args.out_dir, "X_train.csv"), index=False, encoding="utf-8-sig")
    y_tr.to_csv(os.path.join(args.out_dir, "y_train.csv"), index=False, encoding="utf-8-sig")
    X_te.to_csv(os.path.join(args.out_dir, "X_test.csv"),  index=False, encoding="utf-8-sig")
    y_te.to_csv(os.path.join(args.out_dir, "y_test.csv"),  index=False, encoding="utf-8-sig")

    print("OK saved:", args.out_dir)
    print("shape X_train:", X_tr.shape, "X_test:", X_te.shape)

if __name__ == "__main__":
    main()


# python ch10_2_split_encode_save.py --csv data/ch10_dataset.csv --out_dir data/ch10_split

# OK saved: data/ch10_split
# shape X_train: (80, 30) X_test: (20, 30)
