# (챕터10-4) 오분류 샘플 추출: ch10_4_misclassified.py
# 강의안의 “확률이 높은데 틀린 케이스 TOP10” 그대로입니다.

# ch10_4_misclassified.py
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

# OK saved: report/misclassified_samples.csv
#     y_true        p1  y_pred
# 8        0  0.573930       1
# 13       0  0.542196       1
# 5        1  0.454799       0
# 맨앞은 행번호 (pandas의 dataframe이 가진 index번호)

# 각 컬럼 의미는 고정입니다.
#   - y_true: 실제 정답(0=비고평점, 1=고평점)
#   - p1: 모델이 “1일 확률”로 계산한 값(0~1)
#   - y_pred: 최종 예측(기본 threshold=0.5 기준)
#       - p1 ≥ 0.5 → 1
#       - p1 < 0.5 → 0
# 첫 번째 줄(오분류 유형: FP)
#   - y_true=0인데 p1=0.5739라서 y_pred=1
#   - 즉 실제로는 0인데 모델이 1이라고 착각 (False Positive)
# 세 번째 줄(오분류 유형: FN)
#   - y_true=1인데 p1=0.4548라서 y_pred=0
#   - 즉 실제로는 1인데 모델이 0으로 놓침 (False Negative)

# 저장된 CSV 내용 해석(전체 오분류 목록)
# 파일은 “틀린 것만” 모은 리스트입니다.
