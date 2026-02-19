# (9-4) 프롬프트 파일 로드 + 텍스트 1개를 API에 보내 JSON으로 받기
# 프롬프트 파일: prompts/ch9_text_tasks.md
# 파일: ch9_4_prompted_one_call.py
# 목적: “프롬프트 로딩 → API 호출 → JSON 파싱”을 최소 단위로 검증

# 실제 강의에서는 sentiment는 별점 기준으로 하였고, 여기에서는 설명을 기준으로 LLM에게 요청함.

import os, json, re, argparse
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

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

def get_text(df: pd.DataFrame, row: int, text_col: str) -> str:
    if text_col == "auto":
        text_col = auto_pick_text_col(df)
        if not text_col:
            raise RuntimeError("No text column found")
    else:
        if text_col not in df.columns:
            raise RuntimeError(f"text_col not found in CSV: {text_col}")
    text = str(df.iloc[row][text_col]) if row < len(df) else ""
    return text_col, text

def main():
    load_dotenv()

    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books_100.csv")
    ap.add_argument("--prompt", default="prompts/ch9_text_tasks.md")
    ap.add_argument("--row", type=int, default=0)
    ap.add_argument("--text_col", default="auto", help="auto|title|description|...")
    ap.add_argument("--max_chars", type=int, default=4000)
    args = ap.parse_args()

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set (.env 확인)")

    client = OpenAI(api_key=api_key)
    prompt_base = load_prompt(args.prompt)

    df = pd.read_csv(args.csv)
    text_col_used, text = get_text(df, args.row, args.text_col)
    text = (text or "")[: args.max_chars]

    resp = client.responses.create(
        model=model,
        input=prompt_base + "\n\nTEXT:\n" + text,
        temperature=0.2,
    )

    raw = (resp.output_text or "").strip()
    json_text = extract_first_json_object(raw)
    obj = json.loads(json_text)

    print("csv:", args.csv)
    print("row:", args.row)
    print("text_col_used:", text_col_used)
    print("result:", obj)

if __name__ == "__main__":
    main()


# 윈도우에서는 / 대신 \

# (A) 옛날 데이터(title)로 1개 샘플 분석
# python ch9_4_prompted_one_call.py --csv books_100.csv --text_col title --row 2 --prompt prompts/ch9_text_tasks.md

# (B) description 수집된 데이터로 1개 샘플 분석
# python ch9_4_prompted_one_call.py --csv data/books_100_with_desc.csv --text_col description --row 2 --prompt prompts/ch9_text_tasks.md
