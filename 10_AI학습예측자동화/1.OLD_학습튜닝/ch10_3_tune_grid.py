# (10-3) 튜닝: GridSearchCV로 성능 개선
# ch10_3_tune_grid.py

import os, argparse
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--text_col", default="description")
    ap.add_argument("--label_col", default="sentiment")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="report/ch10_grid_best.txt")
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
    }

    gs = GridSearchCV(pipe, grid, cv=3, n_jobs=-1, scoring="accuracy")
    gs.fit(X_train, y_train)

    best = gs.best_estimator_
    test_acc = best.score(X_test, y_test)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(f"best_params: {gs.best_params_}\n")
        f.write(f"cv_best_score: {gs.best_score_:.4f}\n")
        f.write(f"test_accuracy: {test_acc:.4f}\n")

    print("OK saved:", args.out)
    print("best_params:", gs.best_params_)
    print("test_accuracy:", round(test_acc, 4))

if __name__ == "__main__":
    main()


# python ch10_3_tune_grid.py --csv data/ch10_labeled.csv --out report/ch10_grid_best.txt

# python ch10_3_tune_grid.py --csv data/ch10_400_labeled.csv --out report/ch10_400_grid_best.txt
