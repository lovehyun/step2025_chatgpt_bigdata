# (8-3) 프롬프트 파일 로드 + CSV 읽고 + 통계 계산 후 "요청 문자열 만들기"
# 파일: ch8_3_prompted_stats_call.py
# 목적: "프롬프트 설계(파일) + 데이터 기반 통계 계산 + API 호출"을 최소 기능으로 연결
# 프롬프트 파일: prompts/ch8_summary.md

# 당신은 데이터 분석가입니다.
# 아래 JSON(stats)만 근거로 사용해서 한국어로 3문장 요약을 작성하세요.

# 형식:
# 1) 핵심 메시지 (1문장)
# 2) 근거 수치 1~2개 (1문장)
# 3) 다음 액션 1개 (1문장)

# 금지:
# - stats에 없는 사실 추측
# - 원인 단정

# python ch8_3_prompted_stats_call.py --csv books_100.csv
# OK saved: report\ch8_summary.txt
# 1) 전체 데이터의 평균 가격은 약 34.56 GBP입니다.  
# 2) 가격의 최소값은 10.16 GBP, 최대값은 58.11 GBP로, 가격 분포의 범위가 넓습니다.
# 3) 가격 분석을 기반으로 가격 전략을 재조정할 필요가 있습니다.

# python ch8_3_prompted_stats_call.py --csv books_100.csv --winsorize
# OK saved: report\ch8_summary.txt
# 1) 데이터 분석 결과, 가격의 평균은 약 34.58 GBP로 나타났습니다.  
# 2) 100개의 데이터에서 최소 가격은 12.81 GBP, 최대 가격은 57.32 GBP입니다.
# 3) 다음 단계로 가격 분포를 시각화하여 추가적인 인사이트를 도출해야 합니다.

# ch8_3_prompted_stats_call.py
import os
import json
import argparse
import pandas as pd
import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

def ensure_dir(p: str) -> None:
    os.makedirs(p, exist_ok=True)

def iqr_stats(s: pd.Series) -> dict:
    s = pd.to_numeric(s, errors="coerce").dropna()
    if s.empty:
        return {"n": 0}
    q1 = float(s.quantile(0.25))
    q3 = float(s.quantile(0.75))
    return {
        "n": int(s.shape[0]),
        "mean": float(s.mean()),
        "median": float(s.median()),
        "std": float(s.std(ddof=1)) if s.shape[0] > 1 else 0.0,
        "q1": q1, "q3": q3, "iqr": float(q3 - q1),
        "min": float(s.min()), "max": float(s.max()),
        "p01": float(s.quantile(0.01)),
        "p99": float(s.quantile(0.99)),
    }

def winsorize(s: pd.Series, p=0.01) -> pd.Series:
    s2 = pd.to_numeric(s, errors="coerce")
    lo = s2.quantile(p)
    hi = s2.quantile(1 - p)
    return s2.clip(lower=lo, upper=hi)

def load_prompt(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

def main():
    load_dotenv()

    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books.csv")
    ap.add_argument("--prompt", default="prompts/ch8_summary.md")
    ap.add_argument("--outdir", default="report")
    ap.add_argument("--winsorize", action="store_true")
    args = ap.parse_args()

    ensure_dir(args.outdir)

    df = pd.read_csv(args.csv)

    # price 컬럼을 최대한 찾기 (교재 맞춤: price_excl_tax 우선)
    price_col = "price_excl_tax" if "price_excl_tax" in df.columns else None
    if price_col is None:
        # 대체 후보
        for c in ["price_gbp", "price"]:
            if c in df.columns:
                price_col = c
                break
    if price_col is None:
        raise RuntimeError("price column not found (price_excl_tax/price_gbp/price)")

    s = df[price_col]
    if args.winsorize:
        s = winsorize(s)

    stats_payload = {
        "metric": price_col,
        "missing_ratio": float(pd.to_numeric(df[price_col], errors="coerce").isna().mean()),
        "stats": iqr_stats(s),
        "winsorized": bool(args.winsorize),
        "n_rows": int(len(df)),
    }

    prompt_base = load_prompt(args.prompt)
    user_input = prompt_base + "\n\n" + "stats:\n" + json.dumps(stats_payload, ensure_ascii=False, indent=2)

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")

    client = OpenAI(api_key=api_key)
    resp = client.responses.create(
        model=model,
        input=user_input,
        temperature=0.2,
    )
    text = resp.output_text.strip()

    out_path = os.path.join(args.outdir, "ch8_summary.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text + "\n")

    print("OK saved:", out_path)
    print(text)

if __name__ == "__main__":
    main()
