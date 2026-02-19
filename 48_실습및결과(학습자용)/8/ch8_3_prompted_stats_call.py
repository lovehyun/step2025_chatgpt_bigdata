# ch8_3_prompted_stats_call.py
# 목적: "프롬프트 설계(파일) + 데이터 기반 통계 계산 + API 호출"을 최소 기능으로 연결
# 프롬프트 파일: prompts/ch8_summary.md

# python ch8_3_prompted_stats_call.py --csv books_100.csv --winsorize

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
