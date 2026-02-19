# (챕터10-6) 최종 파이프라인: ch10_6_pipeline.py
# “한 번에 끝내고 싶다” 버전입니다. (실습 운영용)

# ch10_6_pipeline.py
import argparse
import subprocess
import sys


def run(cmd):
    print("\n>>", " ".join(cmd))
    r = subprocess.run(cmd, check=False)
    if r.returncode != 0:
        raise SystemExit(r.returncode)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--threshold", type=float, default=0.5)
    ap.add_argument("--prompt", default="prompts/ch10_review.md")
    args = ap.parse_args()

    # 1) 데이터셋 생성(라벨 포함)
    run([sys.executable, "ch10_1_make_dataset.py", "--csv", args.csv, "--out", "data/ch10_dataset.csv"])

    # 2) 인코딩/분할 저장
    run([sys.executable, "ch10_2_split_encode_save.py", "--csv", "data/ch10_dataset.csv", "--out_dir", "data/ch10_split"])

    # 3) 학습/평가 리포트 생성
    run([sys.executable, "ch10_3_train_eval.py", "--split_dir", "data/ch10_split", "--threshold", str(args.threshold)])

    # 4) 오분류 샘플 저장
    run([sys.executable, "ch10_4_misclassified.py", "--pred_csv", "data/ch10_split/pred_test.csv", "--out", "report/misclassified_samples.csv", "--topk", "50"])

    # 5) API로 실험 결과 리뷰(프롬프트 기반 해석)
    run([
        sys.executable, "ch10_5_prompted_review.py",
        "--prompt", args.prompt,
        "--baseline_txt", "report/ch10_baseline.txt",
        "--mis_csv", "report/misclassified_samples.csv",
        "--out", "report/ch10_review.md"
    ])

    print("\nDONE. outputs:")
    print("- data/ch10_dataset.csv")
    print("- data/ch10_split/{X_train,y_train,X_test,y_test,pred_test}.csv")
    print("- report/ch10_baseline.txt")
    print("- report/misclassified_samples.csv")
    print("- report/ch10_review.md (API)")

if __name__ == "__main__":
    main()


# python ch10_6_pipeline.py --csv books_100.csv
# python ch10_6_pipeline.py --csv data/books_100_with_desc.csv --threshold 0.55
