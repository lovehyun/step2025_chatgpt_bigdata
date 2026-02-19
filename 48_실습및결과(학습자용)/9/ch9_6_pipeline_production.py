import os
import json
import re
import time
import argparse
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
from tqdm import tqdm


# -----------------------------
# utils
# -----------------------------
def ensure_dir(p: str) -> None:
    os.makedirs(p, exist_ok=True)

def load_prompt(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

def extract_first_json_object(text: str) -> str:
    """LLM 출력에 앞말/코드펜스가 섞여도 첫 JSON 객체만 잘라 파싱 가능하게."""
    if not text:
        return text
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start:end + 1]
    return text

def auto_pick_text_col(df: pd.DataFrame) -> str:
    for c in ["description", "summary", "title", "text", "review"]:
        if c in df.columns:
            return c
    return None

def rating_to_sentiment(r):
    """강의안 방식: rating 기반 룰 감성."""
    try:
        r = int(float(r))
    except Exception:
        return ""
    if r >= 4:
        return "positive"
    if r == 3:
        return "neutral"
    return "negative"

def make_payload(prompt_base: str, text: str) -> str:
    """프롬프트 + 원문 텍스트 결합(강의안 스타일)"""
    return prompt_base + "\n\n원문:\n\"\"\"\n" + text + "\n\"\"\"\n"

def call_llm_text(client: OpenAI, model: str, prompt_base: str, text: str, task: str, temperature: float):
    """
    task:
      - summary : 문자열 그대로 반환 (불릿 2개 등)
      - classify: JSON dict 반환
    """
    resp = client.responses.create(
        model=model,
        input=make_payload(prompt_base, text),
        temperature=temperature,
    )
    raw = (resp.output_text or "").strip()

    if task == "classify":
        js = extract_first_json_object(raw)
        return json.loads(js)
    return raw


def call_with_retry(client, model, prompt_base, text, task, temperature, retries=2, backoff_sec=1.0):
    last_err = None
    for attempt in range(retries + 1):
        try:
            return call_llm_text(client, model, prompt_base, text, task, temperature)
        except Exception as e:
            last_err = e
            if attempt < retries:
                time.sleep(backoff_sec * (attempt + 1))
            else:
                break
    raise last_err


# -----------------------------
# main
# -----------------------------
def main():
    load_dotenv()

    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True, help="input CSV (추천: books_100_with_desc.csv)")
    ap.add_argument("--outdir", default="data")
    ap.add_argument("--prompt", required=True, help="prompt file path")
    ap.add_argument("--task", choices=["summary", "classify"], required=True)
    ap.add_argument("--text_col", default="auto", help="auto|title|description|...")
    ap.add_argument("--text_n", type=int, default=100)
    ap.add_argument("--max_chars", type=int, default=4000)

    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--backoff", type=float, default=1.0)

    ap.add_argument("--save_every", type=int, default=10, help="임시 저장 주기(행 단위)")
    ap.add_argument("--resume", action="store_true", help="임시저장 파일이 있으면 이어서 진행")
    args = ap.parse_args()

    ensure_dir(args.outdir)

    # OpenAI 설정
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set (.env 확인)")
    client = OpenAI(api_key=api_key)

    # 프롬프트 로드
    prompt_base = load_prompt(args.prompt)

    # CSV 로드
    df = pd.read_csv(args.csv)

    # 텍스트 컬럼 선택
    if args.text_col == "auto":
        text_col = auto_pick_text_col(df)
        if not text_col:
            raise RuntimeError("No text column found (description/title/...)")
    else:
        if args.text_col not in df.columns:
            raise RuntimeError(f"text_col not found in CSV: {args.text_col}")
        text_col = args.text_col

    # 처리 개수 제한
    n = min(args.text_n, len(df))

    # (1) 로컬 피처 생성
    s = df[text_col].astype(str).fillna("")
    local = pd.DataFrame({
        "row_id": df.index.astype(int),
        "text_col": text_col,
        "text_len": s.str.len(),
        "word_count": s.str.split().str.len(),
        "preview": s.str.slice(0, 60),
    })
    if "rating" in df.columns:
        local["sentiment_rule"] = df["rating"].apply(rating_to_sentiment)

    local_path = os.path.join(args.outdir, f"text_local_features_{text_col}.csv")
    local.to_csv(local_path, index=False, encoding="utf-8-sig")

    # (2) LLM 결과 저장 경로
    llm_path = os.path.join(args.outdir, f"text_llm_{args.task}_{text_col}.csv")
    tmp_path = os.path.join(args.outdir, f"_tmp_llm_{args.task}_{text_col}.csv")
    enriched_path = os.path.join(args.outdir, f"text_enriched_{args.task}_{text_col}.csv")

    # (3) resume 처리
    rows = []
    start_idx = 0
    if args.resume and os.path.exists(tmp_path):
        try:
            tmp_df = pd.read_csv(tmp_path)
            rows = tmp_df.to_dict("records")
            done = len(rows)
            start_idx = done
            print(f"[RESUME] found tmp: {tmp_path} (done={done}, remaining={max(0, n-done)})")
        except Exception:
            rows = []
            start_idx = 0

    # (4) LLM 반복 처리 (진행바)
    ok_cnt = 0
    fail_cnt = 0

    # resume 시, 이미 처리된 rows는 ok로 간주(엄밀하게는 모르지만 실습용 OK)
    if start_idx > 0:
        ok_cnt = start_idx

    for i in tqdm(range(start_idx, n), desc=f"LLM {args.task} ({text_col})", unit="row"):
        text = str(df.iloc[i][text_col])[: args.max_chars]

        try:
            result = call_with_retry(
                client=client,
                model=model,
                prompt_base=prompt_base,
                text=text,
                task=args.task,
                temperature=args.temperature,
                retries=args.retries,
                backoff_sec=args.backoff,
            )
            ok_cnt += 1
        except Exception:
            # 실패 시 기본값
            fail_cnt += 1
            result = {} if args.task == "classify" else ""

        if args.task == "classify":
            row = {"row_id": int(df.index[i])}
            if isinstance(result, dict):
                row.update(result)
        else:
            row = {"row_id": int(df.index[i]), "summary": result}

        rows.append(row)

        # 임시 저장
        if args.save_every > 0 and ((i + 1) % args.save_every == 0):
            pd.DataFrame(rows).to_csv(tmp_path, index=False, encoding="utf-8-sig")

    # (5) 최종 저장
    llm_df = pd.DataFrame(rows)
    llm_df.to_csv(llm_path, index=False, encoding="utf-8-sig")

    enriched = local.merge(llm_df, on="row_id", how="left")
    enriched.to_csv(enriched_path, index=False, encoding="utf-8-sig")

    # tmp 파일은 남겨도 되고(재현/검증용), 지우고 싶으면 여기서 삭제 가능
    # if os.path.exists(tmp_path): os.remove(tmp_path)

    print("\nDONE")
    print(f" - processed: {n} rows (ok={ok_cnt}, fail={fail_cnt})")
    print("OK saved:")
    print(" -", local_path)
    print(" -", llm_path)
    print(" -", enriched_path)
    print("tmp (for resume):", tmp_path)
    print("text_col_used:", text_col)
    print("model:", model)

if __name__ == "__main__":
    main()


# 1) description 기반 요약(불릿 2개) 100개 처리 + 진행바
# pip install tqdm
# python ch9_6_pipeline_production.py ^
#   --csv data\books_100_with_desc.csv ^
#   --text_col description ^
#   --task summary ^
#   --prompt prompts\ch9_summary_ko.md ^
#   --text_n 100 ^
#   --save_every 10

# 2) description 기반 분류(JSON) 100개 처리 + 진행바 + 재시도
# python ch9_6_pipeline_production.py ^
#   --csv data\books_100_with_desc.csv ^
#   --text_col description ^
#   --task classify ^
#   --prompt prompts\ch9_classify_json_ko.md ^
#   --text_n 100 ^
#   --retries 2 ^
#   --backoff 1.0 ^
#   --save_every 10

# 3) 중간에 끊겼으면 이어서 실행(resume)
# python ch9_6_pipeline_production.py ^
#   --csv data\books_100_with_desc.csv ^
#   --text_col description ^
#   --task classify ^
#   --prompt prompts\ch9_classify_json_ko.md ^
#   --text_n 100 ^
#   --resume

