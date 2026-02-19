# (챕터10-1) 라벨/피처 준비: ch10_1_make_dataset.py
# 입력: books_100.csv 또는 books_100_with_desc.csv 같은 기존 CSV
# 출력: data/ch10_dataset.csv (학습에 필요한 컬럼만 정리 + 라벨 생성)

# ch10_1_make_dataset.py
import os, argparse
import pandas as pd

def ensure_dir(p): os.makedirs(p, exist_ok=True)

def pick_price_col(df):
    for c in ["price_gbp", "price_excl_tax", "price"]:
        if c in df.columns: return c
    raise RuntimeError("price column not found")

def pick_rating_col(df):
    for c in ["rating_num", "rating"]:
        if c in df.columns: return c
    raise RuntimeError("rating column not found")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", default="data/ch10_dataset.csv")
    ap.add_argument("--high_threshold", type=float, default=4.0)  # rating>=4 => is_high
    args = ap.parse_args()

    ensure_dir(os.path.dirname(args.out) or ".")

    df = pd.read_csv(args.csv)

    price_col  = pick_price_col(df)
    rating_col = pick_rating_col(df)

    # 최소 피처: price, category, title_len (+ 있으면 genre_gpt)
    df["price"] = pd.to_numeric(df[price_col], errors="coerce")
    df["rating_num"] = pd.to_numeric(df[rating_col], errors="coerce")
    if "title" in df.columns:
        df["title_len"] = df["title"].astype(str).str.len()
    else:
        df["title_len"] = 0

    if "category" not in df.columns:
        df["category"] = "Unknown"

    df["is_high"] = (df["rating_num"] >= args.high_threshold).astype(int)

    keep = ["price", "category", "title_len", "is_high"]
    if "genre_gpt" in df.columns:
        keep.append("genre_gpt")

    out_df = df[keep].copy()
    out_df.to_csv(args.out, index=False, encoding="utf-8-sig")
    print("OK saved:", args.out)
    print("columns:", list(out_df.columns))
    print("label ratio(is_high=1):", float(out_df["is_high"].mean()))

if __name__ == "__main__":
    main()


# python ch10_1_make_dataset.py --csv books_100.csv
# python ch10_1_make_dataset.py --csv data/books_100_with_desc.csv --out data/ch10_dataset.csv

# OK saved: data/ch10_dataset.csv
# columns: ['price', 'category', 'title_len', 'is_high']
# label ratio(is_high=1): 0.37

# 이 단계에서 실제로 학습에 사용할 컬럼만 골라서 남겼다는 뜻입니다.
# 컬럼	역할
# price	수치형 피처 (책 가격)
# category	범주형 피처 (책 장르/카테고리)
# title_len	수치형 피처 (제목 길이 → 간단한 텍스트 신호)
# is_high	라벨(y) — 예측 대상

# title, description 같은 원문 텍스트는 이 단계에서는 사용하지 않는다
# → “최소 피처로도 학습 파이프라인을 만들 수 있다”를 보여주기 위함

# label ratio(is_high=1): 0.37
# 의미: 전체 100개 책 중
# 약 37%가 ‘고평점 책’(rating ≥ 4) 로 라벨링되었다는 뜻입니다.
