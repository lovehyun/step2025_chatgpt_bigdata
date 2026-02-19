# (10-4) 최종 파이프라인: 라벨 생성 → 튜닝 → 모델 저장 + 예측 결과 CSV
# ch10_4_pipeline.py (짧게 유지)

# 챕터 10 에서의 결론은?
# 텍스트(description)를 TF-IDF로 수치화하고, 라벨(sentiment)을 예측하는 모델을 만든 뒤, GridSearch로 하이퍼파라미터를 튜닝하여 성능을 개선했다.

import os, argparse
import pandas as pd
from joblib import dump
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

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
    ap.add_argument("--text_col", default="description")
    ap.add_argument("--rating_col", default="rating")
    ap.add_argument("--outdir", default="ch10_out")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)

    df = pd.read_csv(args.csv)
    df["sentiment"] = df[args.rating_col].apply(rating_to_sentiment)
    df = df[df["sentiment"] != ""].copy()

    X = df[args.text_col].astype(str).fillna("")
    y = df["sentiment"].astype(str)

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
    }

    gs = GridSearchCV(pipe, grid, cv=3, n_jobs=-1, scoring="accuracy")
    gs.fit(X_train, y_train)

    best = gs.best_estimator_
    test_acc = best.score(X_test, y_test)

    # 모델 저장
    model_path = os.path.join(args.outdir, "ch10_best_model.joblib")
    dump(best, model_path)

    # 예측 결과 저장
    pred = best.predict(X_test)
    out_pred = pd.DataFrame({"text": X_test.values, "y_true": y_test.values, "y_pred": pred})
    pred_path = os.path.join(args.outdir, "ch10_test_predictions.csv")
    out_pred.to_csv(pred_path, index=False, encoding="utf-8-sig")

    # 요약 저장
    summary_path = os.path.join(args.outdir, "ch10_summary.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"best_params: {gs.best_params_}\n")
        f.write(f"cv_best_score: {gs.best_score_:.4f}\n")
        f.write(f"test_accuracy: {test_acc:.4f}\n")
        f.write(f"model_path: {model_path}\n")
        f.write(f"pred_path: {pred_path}\n")

    print("OK saved:")
    print(" -", model_path)
    print(" -", pred_path)
    print(" -", summary_path)
    print("test_accuracy:", round(test_acc, 4))

if __name__ == "__main__":
    main()


# python ch10_4_pipeline.py --csv data/books_100_with_desc.csv --text_col description --rating_col rating --outdir ch10_out

