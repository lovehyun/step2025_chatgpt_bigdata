# (8-4) 최종 통합 코드(챕터8 완료본)
# 파일: ch8_4_pipeline.py
# 입력: --csv
# 처리:
#   - 통계(KPI snapshot) 생성 (원본 / winsorize 옵션에 따라 만들고 저장)
#   - 프롬프트 로드
#   - API 요약 생성
# 출력:
#   - data/kpi_snapshot.csv
#   - report/summary.md

# KPI로 저장하는 값은 "가격 컬럼(예: price_gbp)의 기초 통계 요약 + 데이터 품질(결측)" 입니다.

# python ch8_4_pipeline.py --csv books_100.csv --prompt prompts/ch8_summary.md

# ch8_4_pipeline.py
import os
import json
import argparse
from datetime import datetime

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI


def ensure_dir(p: str) -> None:
    os.makedirs(p, exist_ok=True)


def load_prompt(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def pick_price_col(df: pd.DataFrame) -> str:
    for c in ["price_excl_tax", "price_gbp", "price"]:
        if c in df.columns:
            return c
    raise RuntimeError("price column not found (price_excl_tax/price_gbp/price)")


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
        "q1": q1,
        "q3": q3,
        "iqr": float(q3 - q1),
        "min": float(s.min()),
        "max": float(s.max()),
        "p01": float(s.quantile(0.01)),
        "p99": float(s.quantile(0.99)),
    }


def winsorize(s: pd.Series, p=0.01) -> pd.Series:
    s2 = pd.to_numeric(s, errors="coerce")
    lo = s2.quantile(p)
    hi = s2.quantile(1 - p)
    return s2.clip(lower=lo, upper=hi)


def make_kpi_payload(df: pd.DataFrame, metric_col: str, use_winsor: bool) -> dict:
    raw = pd.to_numeric(df[metric_col], errors="coerce")
    s = winsorize(raw) if use_winsor else raw
    return {
        "metric": metric_col,
        "winsorized": bool(use_winsor),
        "n_rows": int(len(df)),
        "missing_ratio": float(raw.isna().mean()),
        "stats": iqr_stats(s),
    }


def payload_to_table(payload: dict) -> pd.DataFrame:
    st = payload["stats"]
    row = {
        "metric": payload["metric"],
        "winsorized": payload["winsorized"],
        "n_rows": payload["n_rows"],
        "missing_ratio": payload["missing_ratio"],
        **st,
    }
    return pd.DataFrame([row])


def call_openai_summary(client: OpenAI, model: str, prompt_base: str, payload: dict) -> str:
    user_input = prompt_base + "\n\nstats:\n" + json.dumps(payload, ensure_ascii=False, indent=2)
    resp = client.responses.create(
        model=model,
        input=user_input,
        temperature=0.2,
    )
    return resp.output_text.strip()


def main():
    load_dotenv()

    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books.csv")
    ap.add_argument("--prompt", default="prompts/ch8_summary.md")
    ap.add_argument("--data_dir", default="data")
    ap.add_argument("--report_dir", default="report")
    ap.add_argument("--winsorize", action="store_true")
    args = ap.parse_args()

    ensure_dir(args.data_dir)
    ensure_dir(args.report_dir)

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set (.env 확인)")

    client = OpenAI(api_key=api_key)

    df = pd.read_csv(args.csv)
    metric_col = pick_price_col(df)

    # 여기서부터: 선택된 모드(winsorize) 하나만 진행
    use_w = bool(args.winsorize)
    payload = make_kpi_payload(df, metric_col, use_winsor=use_w)
    kpi_df = payload_to_table(payload)

    suffix = "winsor" if use_w else "raw"

    kpi_path = os.path.join(args.data_dir, f"kpi_snapshot_{suffix}.csv")
    kpi_df.to_csv(kpi_path, index=False, encoding="utf-8-sig")

    prompt_base = load_prompt(args.prompt)
    summary_text = call_openai_summary(client, model, prompt_base, payload)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    md_path = os.path.join(args.report_dir, f"summary_{suffix}.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Chapter 8: Stats Summary (API)\n")
        f.write(f"- generated: {now}\n")
        f.write(f"- model: {model}\n")
        f.write(f"- csv: {args.csv}\n")
        f.write(f"- metric: {metric_col}\n")
        f.write(f"- mode: {suffix}\n\n")
        f.write("## KPI Snapshot\n")
        f.write(f"- `{kpi_path}`\n\n")
        f.write("## Summary (3 sentences)\n")
        f.write(summary_text + "\n")

    print("OK saved:", kpi_path, md_path)


if __name__ == "__main__":
    main()
