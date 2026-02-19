# pip install scikit-learn joblib pandas python-dotenv

# 챕터10 목표(한 문장)
# 텍스트(description)와 기본 수치 피처를 이용해 라벨(예: sentiment)을 예측하는 간단한 ML 모델을 만들고, GridSearch로 성능을 개선한다.
# 라벨(sentiment)은 강의안대로 rating→pos/neu/neg 룰로 생성 (LLM에 맡기지 않음)
# 텍스트 피처는 TF-IDF
# 모델은 LogisticRegression(가볍고 교육용으로 좋음)

# (10-1) 라벨 생성: rating → sentiment (룰 기반)
# ch10_1_make_label.py

import os, argparse
import pandas as pd

def rating_to_sentiment(r):
    try:
        r = int(float(r))
    except Exception:
        return ""
    if r >= 4: return "positive"
    if r == 3: return "neutral"
    return "negative"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", default="data/ch10_labeled.csv")
    ap.add_argument("--rating_col", default="rating")
    ap.add_argument("--text_col", default="description")
    args = ap.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    df = pd.read_csv(args.csv)

    if args.rating_col not in df.columns:
        raise RuntimeError(f"missing rating_col: {args.rating_col}")
    if args.text_col not in df.columns:
        raise RuntimeError(f"missing text_col: {args.text_col}")

    df["sentiment"] = df[args.rating_col].apply(rating_to_sentiment)
    df = df[df["sentiment"] != ""].copy()

    df.to_csv(args.out, index=False, encoding="utf-8-sig")
    print("OK saved:", args.out)
    print(df["sentiment"].value_counts())

if __name__ == "__main__":
    main()


# python ch10_1_make_label.py --csv data/books_100_with_desc.csv --out data/ch10_labeled.csv --text_col description

# python ch10_1_make_label.py --csv data/books_400_with_desc.csv --out data/ch10_400_labeled.csv --text_col description
