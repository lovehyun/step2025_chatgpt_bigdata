# (9-2) URL CSV를 읽어서 description 수집 → 새 CSV 생성
# 파일: ch9_2_fetch_descriptions.py
# 입력: --csv books_100.csv + --url book_urls_100.csv
# 출력: data/books_100_with_desc.csv
# ⚠️ URL CSV는 detail_url 컬럼이 있다고 가정합니다(없으면 컬럼명만 바꾸면 됩니다).

import os, time, argparse
import pandas as pd
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

def ensure_dir(p: str) -> None:
    os.makedirs(p, exist_ok=True)

def fetch_description(url: str, timeout=15) -> str:
    headers = {"User-Agent": "STEP-TextAutomation/1.0 (+educational)"}
    r = requests.get(url, headers=headers, timeout=timeout)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")

    # books.toscrape: <div id="product_description"> 다음 형제 <p>가 설명인 경우가 많음
    desc_div = soup.select_one("#product_description")
    if not desc_div:
        return ""
    p = desc_div.find_next_sibling("p")
    if not p:
        return ""
    return p.get_text(strip=True)

def main():
    load_dotenv()

    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books_100.csv")
    ap.add_argument("--url", default="book_urls_100.csv")
    ap.add_argument("--url_col", default="detail_url")
    ap.add_argument("--outdir", default="data")
    ap.add_argument("--sleep", type=float, default=0.2)
    args = ap.parse_args()

    ensure_dir(args.outdir)

    df_books = pd.read_csv(args.csv)
    df_urls = pd.read_csv(args.url)

    if args.url_col not in df_urls.columns:
        raise RuntimeError(f"URL CSV must have '{args.url_col}' column")

    if len(df_books) != len(df_urls):
        raise RuntimeError(f"Row count mismatch: books={len(df_books)}, urls={len(df_urls)}")

    descs = []
    urls = df_urls[args.url_col].astype(str).tolist()

    for i, u in enumerate(urls):
        try:
            desc = fetch_description(u)
        except Exception:
            desc = ""
        descs.append(desc)
        time.sleep(args.sleep)

        if (i + 1) % 10 == 0:
            print(f"fetched: {i+1}/{len(urls)}")

    out = df_books.copy()
    out["detail_url"] = urls
    out["description"] = descs

    out_path = os.path.join(args.outdir, "books_100_with_desc.csv")
    # out_path = os.path.join(args.outdir, "books_400_with_desc.csv")
    out.to_csv(out_path, index=False, encoding="utf-8-sig")

    empty_ratio = (out["description"].fillna("").eq("")).mean()
    print("OK saved:", out_path)
    print("desc_empty_ratio:", empty_ratio)

if __name__ == "__main__":
    main()

# python ch9_2_fetch_descriptions.py --csv books_100.csv --url book_urls_100.csv --url_col detail_url --sleep 0.2

# python ch9_2_fetch_descriptions.py --csv books_400.csv --url book_urls_400.csv --url_col detail_url --sleep 0.2
