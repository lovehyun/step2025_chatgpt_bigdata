# (챕터10-3) 베이스라인 학습/평가: ch10_3_train_eval.py
# 출력: report/ch10_baseline.txt, report/metrics_ch10.json, data/ch10_split/pred_test.csv
# 지표: Accuracy + F1

# ch10_3_train_eval.py
import os, json, argparse
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix

def ensure_dir(p): os.makedirs(p, exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split_dir", default="data/ch10_split")
    ap.add_argument("--report_dir", default="report")
    ap.add_argument("--threshold", type=float, default=0.5)  # 필요시 조정
    args = ap.parse_args()

    ensure_dir(args.report_dir)

    X_tr = pd.read_csv(os.path.join(args.split_dir, "X_train.csv"))
    y_tr = pd.read_csv(os.path.join(args.split_dir, "y_train.csv")).iloc[:,0].astype(int)
    X_te = pd.read_csv(os.path.join(args.split_dir, "X_test.csv"))
    y_te = pd.read_csv(os.path.join(args.split_dir, "y_test.csv")).iloc[:,0].astype(int)

    clf = LogisticRegression(max_iter=2000)
    clf.fit(X_tr, y_tr)

    proba = clf.predict_proba(X_te)[:, 1]
    pred = (proba >= args.threshold).astype(int)

    acc = accuracy_score(y_te, pred)
    f1  = f1_score(y_te, pred)

    cm = confusion_matrix(y_te, pred).tolist()
    rep = classification_report(y_te, pred, digits=4)

    # pred 저장(오류 분석에서 재사용)
    out_pred = pd.DataFrame({"y_true": y_te, "p1": proba, "y_pred": pred})
    out_pred.to_csv(os.path.join(args.split_dir, "pred_test.csv"), index=False, encoding="utf-8-sig")

    metrics = {"accuracy": acc, "f1": f1, "threshold": args.threshold, "confusion_matrix": cm}
    with open(os.path.join(args.report_dir, "metrics_ch10.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)

    with open(os.path.join(args.report_dir, "ch10_baseline.txt"), "w", encoding="utf-8") as f:
        f.write(f"accuracy: {acc:.4f}\n")
        f.write(f"f1: {f1:.4f}\n")
        f.write("confusion_matrix:\n")
        f.write(str(cm) + "\n\n")
        f.write("classification_report:\n")
        f.write(rep + "\n")

    print("OK saved:", "report/ch10_baseline.txt", "report/metrics_ch10.json", "data/ch10_split/pred_test.csv")
    print("accuracy:", round(acc, 4), "f1:", round(f1, 4))

if __name__ == "__main__":
    main()

# python ch10_3_train_eval.py --split_dir data/ch10_split --threshold 0.5

# OK saved: report/ch10_baseline.txt report/metrics_ch10.json data/ch10_split/pred_test.csv
# accuracy: 0.65 f1: 0.2222

# report/ch10_baseline.txt 해석:

# 1) 혼동행렬(confusion_matrix) 해석
# [[12, 2],
#  [ 5, 1]]
# 행(row)=실제값(y_true), 열(col)=예측값(y_pred) 입니다.
# TN=12: 실제 0인데 0으로 맞춤
# FP=2 : 실제 0인데 1로 잘못 예측
# FN=5 : 실제 1인데 0으로 놓침 ← 가장 큰 문제
# TP=1 : 실제 1인데 1로 맞춤
# 즉, 테스트 20개 중에서:
# 0(비고평점) 14개는 거의 잘 맞춤(12/14)
# 1(고평점) 6개는 거의 못 맞춤(1/6)

# 2) accuracy 0.65가 “좋아 보이는데 위험한” 이유
# 테스트셋에서 0이 14개로 더 많습니다.
# 모델이 0을 잘 맞추기만 해도 accuracy는 올라갑니다.
# 실제로 모델은 0을 14개 중 12개 맞췄고, 그 덕에 accuracy가 0.65가 나온 겁니다.
# 하지만 우리가 진짜 관심 있는 건 보통 “1(고평점)”을 얼마나 잘 잡느냐인데, 여기서는 매우 낮습니다.

# 3) 라벨(1)에 대한 precision/recall/f1 해석
# 리포트에서 클래스 1을 보시면:
#   - precision(1) = 0.3333
#     “고평점(1)이라고 예측한 것”이 총 3개(= TP 1 + FP 2)인데
#     그중 진짜 고평점은 1개뿐
#       → 1/3 = 0.3333
#   - recall(1) = 0.1667
#     실제 고평점이 6개인데
#     그중 1개만 잡음
#       → 1/6 = 0.1667
#   - f1(1) = 0.2222
#     precision과 recall이 둘 다 낮으니 F1도 낮음
# 한 줄로: 고평점(1)을 거의 못 찾아내는 모델입니다.
