# ch9_5_pipeline.py (파일 기반 I/O, text_col 선택 지원)
# 입력: 
#   --csv (description 포함된 CSV 권장)
#   --text_col auto|title|description
#   --task summary|classify (강의안 프롬프트 유형 분리)
# 출력:
#   - data/text_local_features_{text_col}.csv
#   - data/text_llm_{task}_{text_col}.csv
#   - data/text_enriched_{task}_{text_col}.csv
# 프롬프트 파일 준비(예시)
#   - prompts/ch9_summary_ko.md : “2문장 불릿 요약(한글)”
#   - prompts/ch9_classify_json_ko.md : “난이도/분위기/주제/이유 JSON”

import os, json, re, argparse
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

# -----------------------------
# utils
# -----------------------------
def ensure_dir(p: str) -> None:
    os.makedirs(p, exist_ok=True)

def load_prompt(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

def extract_first_json_object(text: str) -> str:
    if not text:
        return text
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start:end+1]
    return text

def auto_pick_text_col(df: pd.DataFrame) -> str:
    for c in ["description", "summary", "title", "text", "review"]:
        if c in df.columns:
            return c
    return None

def rating_to_sentiment(r):
    try:
        r = int(float(r))
    except Exception:
        return ""
    if r >= 4:
        return "positive"
    if r == 3:
        return "neutral"
    return "negative"

def call_llm_text(client: OpenAI, model: str, prompt_base: str, text: str, task: str):
    """
    task:
      - summary: 텍스트 결과(불릿 2개 등)를 그대로 반환
      - classify: JSON 결과를 dict로 반환
    """
    resp = client.responses.create(
        model=model,
        input=prompt_base + "\n\n원문:\n\"\"\"\n" + text + "\n\"\"\"\n",
        temperature=0.2,
    )
    raw = (resp.output_text or "").strip()

    if task == "classify":
        js = extract_first_json_object(raw)
        return json.loads(js)  # dict
    else:
        return raw  # str

# -----------------------------
# main
# -----------------------------
def main():
    load_dotenv()

    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True, help="input CSV (recommended: books_100_with_desc.csv)")
    ap.add_argument("--outdir", default="data")
    ap.add_argument("--prompt", required=True, help="prompt file path")
    ap.add_argument("--task", choices=["summary", "classify"], required=True)
    ap.add_argument("--text_col", default="auto", help="auto|title|description|...")
    ap.add_argument("--text_n", type=int, default=30)
    ap.add_argument("--max_chars", type=int, default=4000)
    ap.add_argument("--head", type=int, default=5)
    args = ap.parse_args()

    ensure_dir(args.outdir)

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set (.env 확인)")

    client = OpenAI(api_key=api_key)
    prompt_base = load_prompt(args.prompt)

    # 1) Load CSV
    df = pd.read_csv(args.csv)

    # 2) pick text column
    if args.text_col == "auto":
        text_col = auto_pick_text_col(df)
        if not text_col:
            raise RuntimeError("No text column found (description/title/...)")
    else:
        if args.text_col not in df.columns:
            raise RuntimeError(f"text_col not found in CSV: {args.text_col}")
        text_col = args.text_col

    # 3) local features
    s = df[text_col].astype(str).fillna("")
    local = pd.DataFrame({
        "row_id": df.index.astype(int),
        "text_col": text_col,
        "text_len": s.str.len(),
        "word_count": s.str.split().str.len(),
        "preview": s.str.slice(0, 60),
    })

    # 감성은 강의안 방식: rating 기반 룰(있을 때만)
    if "rating" in df.columns:
        local["sentiment_rule"] = df["rating"].apply(rating_to_sentiment)

    print("text_col_used:", text_col)
    print(local.head(args.head))

    local_path = os.path.join(args.outdir, f"text_local_features_{text_col}.csv")
    local.to_csv(local_path, index=False, encoding="utf-8-sig")

    # 4) LLM results for N rows
    n = min(args.text_n, len(df))
    rows = []

    for i in range(n):
        text = str(df.iloc[i][text_col])[: args.max_chars]

        try:
            result = call_llm_text(client, model, prompt_base, text, args.task)
        except Exception:
            result = {} if args.task == "classify" else ""

        if args.task == "classify":
            row = {"row_id": int(df.index[i])}
            row.update(result if isinstance(result, dict) else {})
        else:
            row = {"row_id": int(df.index[i]), "summary": result}

        rows.append(row)

    llm_df = pd.DataFrame(rows)

    llm_path = os.path.join(args.outdir, f"text_llm_{args.task}_{text_col}.csv")
    llm_df.to_csv(llm_path, index=False, encoding="utf-8-sig")

    # 5) merge enriched
    enriched = local.merge(llm_df, on="row_id", how="left")
    enriched_path = os.path.join(args.outdir, f"text_enriched_{args.task}_{text_col}.csv")
    enriched.to_csv(enriched_path, index=False, encoding="utf-8-sig")

    print("OK saved:")
    print(" -", local_path)
    print(" -", llm_path)
    print(" -", enriched_path)

if __name__ == "__main__":
    main()


# 1) description 기반 “요약” 자동화
# python ch9_5_pipeline.py --csv data\books_100_with_desc.csv --text_col description --task summary --prompt prompts\ch9_summary_ko.md --text_n 30 --outdir data

# 2) description 기반 “분류(JSON)” 자동화
# python ch9_5_pipeline.py --csv data\books_100_with_desc.csv --text_col description --task classify --prompt prompts\ch9_classify_json_ko.md --text_n 30 --outdir data

# 출력:
# data/text_local_features_description.csv
# data/text_llm_classify_description.csv
# data/text_enriched_classify_description.csv

# 3) 옛날 데이터(title)로도 가능(테스트/대체)
# python ch9_5_pipeline.py --csv books_100.csv --text_col title --task summary --prompt prompts\ch9_summary_ko.md --text_n 10 --outdir data
