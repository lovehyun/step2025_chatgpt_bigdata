# (9-3) description이 포함된 새 CSV로 로컬 텍스트 피처 생성
# 파일: ch9_3_text_local_features.py
# 입력: --csv data/books_100_with_desc.csv
#   --csv : 입력 CSV
#   --text_col title : title로 분석(옛날 데이터 OK)
#   --text_col description : description로 분석(크롤링 후 데이터 OK)
#   --text_col auto : description 우선, 없으면 title (기본)
# 출력: data/ch9_text_local_features.csv

# 9-3은 LLM 분석이 아닙니다.
# preview: “앞에 몇 글자만 잘라서 보여주는 미리보기” 맞습니다.
# text_len, word_count: 텍스트의 기본 길이 특성(로컬 피처)
# 즉, 9-3의 목적/결론은:
# “텍스트 컬럼을 선택해서(옵션으로) 로컬에서 기초 피처를 만들고, 이후 단계에서 붙일 LLM 결과와 merge할 준비(row_id)를 끝낸다.”

import os, argparse
import pandas as pd
from dotenv import load_dotenv

def ensure_dir(p: str) -> None:
    os.makedirs(p, exist_ok=True)

def auto_pick_text_col(df: pd.DataFrame) -> str:
    for c in ["description", "summary", "title", "text", "review"]:
        if c in df.columns:
            return c
    return None

def main():
    load_dotenv()

    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books_100.csv")
    ap.add_argument("--outdir", default="data")
    ap.add_argument("--head", type=int, default=10)
    ap.add_argument("--text_col", default="auto", help="auto|title|description|...")
    ap.add_argument("--preview_chars", type=int, default=60)
    args = ap.parse_args()

    ensure_dir(args.outdir)

    df = pd.read_csv(args.csv)

    if args.text_col == "auto":
        text_col = auto_pick_text_col(df)
        if not text_col:
            raise RuntimeError("No text column found")
    else:
        text_col = args.text_col
        if text_col not in df.columns:
            raise RuntimeError(f"text_col not found in CSV: {text_col}")

    s = df[text_col].astype(str).fillna("")

    out = pd.DataFrame({
        "row_id": df.index.astype(int),
        "text_col": text_col,
        "text_len": s.str.len(),
        "word_count": s.str.split().str.len(),
        "preview": s.str.slice(0, args.preview_chars),
    })

    print("text_col:", text_col)
    print(out.head(args.head))

    # 모드별 파일명으로 저장(덮어쓰기 방지)
    safe_col = text_col.replace("/", "_")
    out_path = os.path.join(args.outdir, f"ch9_text_local_features_{safe_col}.csv")
    out.to_csv(out_path, index=False, encoding="utf-8-sig")
    print("OK saved:", out_path)

if __name__ == "__main__":
    main()


# (A) 옛날 데이터에서 title로만 연습
# python ch9_3_text_local_features.py --csv books_100.csv --text_col title --head 5

# (B) description을 수집한 데이터로 description 기반 처리
# python ch9_3_text_local_features.py --csv data/books_100_with_desc.csv --text_col description --head 5

# (C) 자동 선택(기본): description 있으면 description, 없으면 title
# python ch9_3_text_local_features.py --csv data/books_100_with_desc.csv
