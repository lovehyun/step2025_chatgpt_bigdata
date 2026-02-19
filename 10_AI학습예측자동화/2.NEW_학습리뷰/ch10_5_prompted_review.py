# API로 “실험 결과 해석” 요청 코드
# 파일: ch10_5_prompted_review.py

import os
import argparse
from datetime import datetime

from dotenv import load_dotenv
from openai import OpenAI


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def ensure_dir(p: str) -> None:
    os.makedirs(p, exist_ok=True)


def call_openai_review(client: OpenAI, model: str, prompt_base: str, bundle: str) -> str:
    # Responses API: input에 문자열 그대로 넣으면 됩니다. :contentReference[oaicite:1]{index=1}
    resp = client.responses.create(
        model=model,
        input=prompt_base + "\n\n---\n\n" + bundle,
        temperature=0.2,
    )
    # 표준: resp.output_text :contentReference[oaicite:2]{index=2}
    return (resp.output_text or "").strip()


def main():
    load_dotenv()

    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", default="prompts/ch10_review.md")
    ap.add_argument("--baseline_txt", default="report/ch10_baseline.txt")
    ap.add_argument("--mis_csv", default="report/misclassified_samples.csv")
    ap.add_argument("--out", default="report/ch10_review.md")
    args = ap.parse_args()

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set (.env 확인)")

    ensure_dir(os.path.dirname(args.out) or ".")

    prompt_base = read_text(args.prompt)
    baseline = read_text(args.baseline_txt)
    mis = read_text(args.mis_csv)

    # 모델에 넘길 “결과 묶음”
    bundle = (
        f"[FILES]\n"
        f"- baseline: {args.baseline_txt}\n"
        f"- misclassified: {args.mis_csv}\n\n"
        f"[BASELINE_REPORT]\n{baseline}\n\n"
        f"[MISCLASSIFIED_CSV]\n{mis}\n"
    )

    client = OpenAI(api_key=api_key)
    review = call_openai_review(client, model, prompt_base, bundle)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(args.out, "w", encoding="utf-8") as f:
        f.write("# Chapter 10: Model Review (API)\n")
        f.write(f"- generated: {now}\n")
        f.write(f"- model: {model}\n")
        f.write(f"- prompt: {args.prompt}\n")
        f.write(f"- baseline: {args.baseline_txt}\n")
        f.write(f"- mis: {args.mis_csv}\n\n")
        f.write(review + "\n")

    print("OK saved:", args.out)


if __name__ == "__main__":
    main()


# python ch10_5_prompted_review.py --prompt prompts\ch10_review.md --baseline_txt report\ch10_baseline.txt --mis_csv report\misclassified_samples.csv --out report\ch10_review.md

# python ch10_5_prompted_review.py --prompt prompts\ch10_review_better.md --baseline_txt report\ch10_baseline.txt --mis_csv report\misclassified_samples.csv --out report\ch10_review_better.md
