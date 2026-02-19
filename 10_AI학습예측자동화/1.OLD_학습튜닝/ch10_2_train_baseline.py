# (10-2) 베이스라인 학습: TF-IDF + 로지스틱 회귀
# ch10_2_train_baseline.py
import os, argparse
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--text_col", default="description")
    ap.add_argument("--label_col", default="sentiment")
    ap.add_argument("--test_size", type=float, default=0.2)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="report/ch10_baseline.txt")
    args = ap.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    df = pd.read_csv(args.csv)
    X = df[args.text_col].astype(str).fillna("")
    y = df[args.label_col].astype(str)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=args.test_size, random_state=args.seed, stratify=y
    )

    clf = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=8000, ngram_range=(1,2))),
        ("lr", LogisticRegression(max_iter=1000))
    ])

    clf.fit(X_train, y_train)
    pred = clf.predict(X_test)

    acc = accuracy_score(y_test, pred)
    rep = classification_report(y_test, pred)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(f"accuracy: {acc:.4f}\n\n")
        f.write(rep)

    print("OK saved:", args.out)
    print("accuracy:", round(acc, 4))

if __name__ == "__main__":
    main()


# python ch10_2_train_baseline.py --csv data/ch10_labeled.csv --text_col description --label_col sentiment --out report\ch10_baseline.txt

# python ch10_2_train_baseline.py --csv data/text_enriched_summary_description.csv --text_col summary --label_col sentiment_rule --out report\ch10_baseline_summary.txt

# python ch10_2_train_baseline.py --csv data/ch10_400_labeled.csv --text_col description --label_col sentiment --out report/ch10_books400_baseline_description.txt


# 1️⃣ 이 경고(Warning)는 무슨 뜻인가요?
# 메시지 핵심
# UndefinedMetricWarning:
# Precision is ill-defined and being set to 0.0
# in labels with no predicted samples

# 사람 말로 번역하면
# 어떤 클래스(라벨)는 모델이 아예 한 번도 예측하지 않았기 때문에
# 그 클래스의 precision을 계산할 수 없어서 0으로 처리했다

# 즉, 실제 정답에는 그 라벨이 존재
# 하지만 모델 예측 결과에는 그 라벨이 한 번도 안 나옴

# ➡️ 그래서 precision이 정의되지 않음

# 2️⃣ 왜 이런 일이 생겼나? (이 데이터에선 아주 자연스러움)
# 이유 1️⃣ 데이터가 너무 작음 (100개 내외)
# train/test split 후
# 한 클래스가 test에 3~4개밖에 없는 상황 가능

# 이유 2️⃣ sentiment 라벨이 불균형함
# rating → sentiment 규칙 때문에 보통 이렇게 됩니다:
# ⭐⭐⭐⭐, ⭐⭐⭐⭐⭐ → positive (많음)
# ⭐⭐⭐ → neutral (적음)
# ⭐, ⭐⭐ → negative (아주 적음)
