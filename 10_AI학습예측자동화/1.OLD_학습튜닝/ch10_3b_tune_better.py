# 지금 데이터는 클래스 불균형입니다.
# 예를 들면:
#   - positive: 70
#   - neutral: 20
#   - negative: 10
# 이때 모델이:
# “전부 positive”라고 예측 해도:
#   - accuracy = 70%
# accuracy는 높지만, neutral/negative는 전혀 맞추지 못함
#
# (2) Precision / Recall / F1 복습 (아주 간단히)
# Precision
# → “positive라고 한 것 중에 진짜 positive 비율”
# Recall
# → “진짜 positive 중에서 맞춘 비율”
# F1-score
# → Precision과 Recall의 균형 평균
# (둘 중 하나라도 낮으면 F1은 낮아짐)
#
# (3) macro가 붙으면 무슨 뜻?
# f1_macro의 계산 방식
# 1. 클래스별 F1을 각각 계산
#   - F1_positive
#   - F1_neutral
#   - F1_negative
# 2. 그냥 평균을 냄 (가중치 없음)
#   - f1_macro = (F1_pos + F1_neu + F1_neg) / 3
# 👉 소수 클래스도 “동등한 1표”를 가짐

# f1_macro는 각 클래스의 성능을 동일한 비중으로 평가하기 때문에, 클래스 불균형 상황에서 모델의 진짜 분류 능력을 더 잘 보여준다.

# 아래는 기존 ch10_3_tune_grid.py에서 최소 변경만 한 버전입니다.
# 핵심 변경점
#   - scoring="f1_macro"
#   - class_weight를 GridSearch에 포함

import os, argparse
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--text_col", default="description")
    ap.add_argument("--label_col", default="sentiment")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="report/ch10_grid_f1macro.txt")
    args = ap.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    df = pd.read_csv(args.csv)
    X = df[args.text_col].astype(str).fillna("")
    y = df[args.label_col].astype(str)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=args.seed, stratify=y
    )

    pipe = Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("lr", LogisticRegression(max_iter=2000))
    ])

    grid = {
        "tfidf__max_features": [3000, 8000],
        "tfidf__ngram_range": [(1,1), (1,2)],
        "lr__C": [0.5, 1.0, 2.0],
        "lr__class_weight": [None, "balanced"],  # ⭐ 핵심
    }

    gs = GridSearchCV(
        pipe,
        grid,
        cv=3,
        n_jobs=-1,
        scoring="f1_macro"  # ⭐ 핵심
    )
    gs.fit(X_train, y_train)

    best = gs.best_estimator_
    y_pred = best.predict(X_test)

    test_f1 = f1_score(y_test, y_pred, average="macro")

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(f"best_params: {gs.best_params_}\n")
        f.write(f"cv_best_f1_macro: {gs.best_score_:.4f}\n")
        f.write(f"test_f1_macro: {test_f1:.4f}\n")

    print("OK saved:", args.out)
    print("best_params:", gs.best_params_)
    print("test_f1_macro:", round(test_f1, 4))

if __name__ == "__main__":
    main()


# python ch10_3b_tune_better.py --csv data/ch10_labeled.csv --text_col description --label_col sentiment --out report/ch10_grid_f1macro.txt

# python ch10_3b_tune_better.py --csv data/ch10_400_labeled.csv --text_col description --label_col sentiment --out report/ch10_grid_f1macro.txt
