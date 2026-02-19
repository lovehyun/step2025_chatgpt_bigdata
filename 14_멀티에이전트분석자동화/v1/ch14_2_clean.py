# ch14_2_clean.py
# Cleaner Agent: raw -> curated(정제된 CSV)
#
# 목적(강의 관점):
# - HTML 같은 원본을 "분석 가능한 표 형태(CSV)"로 바꿉니다.
# - 컬럼을 고정하면, 이후 단계(분석/리포트)가 단순해집니다.
#
# 입력:
# - data/raw/VYYYY-MM-DD/page-*.html
#
# 출력:
# - data/curated/VYYYY-MM-DD/books.csv  (columns: title, price_gbp, rating, category, stock_qty)
#
# 실행:
#   python ch14_2_clean.py

from pathlib import Path
import re
import pandas as pd
from bs4 import BeautifulSoup

from ch14_0_config import CFG
from ch14_0_utils import ensure_dir, load_state, get_virtual_date, now_iso, log_error

RATING_MAP = {"One":1,"Two":2,"Three":3,"Four":4,"Five":5}

def parse_page(html: str):
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("article.product_pod")
    rows = []
    for c in cards:
        title = (c.select_one("h3 a") or {}).get("title", "")
        price_txt = (c.select_one(".price_color") or {}).get_text(strip=True)  # '£51.77'
        price = re.sub(r"[^\d\.]", "", price_txt)
        price_gbp = float(price) if price else None

        rating_cls = (c.select_one("p.star-rating") or {}).get("class", [])
        rating_word = next((x for x in rating_cls if x in RATING_MAP), None)
        rating = RATING_MAP.get(rating_word) if rating_word else None

        # books.toscrape 목록 페이지에서는 category/stock이 직접 없으므로,
        # 실습 난이도 낮추기 위해 "가짜 category/stock"을 간단히 생성합니다.
        # (확장: 상세 페이지까지 들어가서 진짜로 가져오게 만들 수 있음)
        category = "Unknown"
        stock_qty = None

        rows.append({
            "title": title,
            "price_gbp": price_gbp,
            "rating": rating,
            "category": category,
            "stock_qty": stock_qty,
        })
    return rows

def main() -> int:
    state = load_state(CFG.state_file)
    vdate = get_virtual_date(state)
    vtag = vdate.strftime("V%Y-%m-%d")

    raw_dir = CFG.raw_dir / vtag
    out_dir = CFG.curated_dir / vtag
    ensure_dir(out_dir)

    try:
        html_files = sorted(raw_dir.glob("page-*.html"))
        if not html_files:
            # fallback: books_100.csv가 있으면 그것으로 curated를 만든다(수업 안정성)
            if CFG.fallback_csv.exists():
                df = pd.read_csv(CFG.fallback_csv)
                # 필요한 컬럼만 맞춰서 저장(없으면 비우거나 변환)
                out = out_dir / "books.csv"
                cols = ["title","price_gbp","rating","category","stock_qty"]
                for c in cols:
                    if c not in df.columns:
                        df[c] = None
                df[cols].to_csv(out, index=False, encoding="utf-8-sig")
                print(f"[{now_iso()}] raw missing -> used fallback:", out)
                return 0
            print("No raw html files and no fallback csv.")
            return 1

        rows = []
        for f in html_files:
            html = f.read_text(encoding="utf-8", errors="ignore")
            rows.extend(parse_page(html))

        df = pd.DataFrame(rows)
        out = out_dir / "books.csv"
        df.to_csv(out, index=False, encoding="utf-8-sig")
        print(f"[{now_iso()}] saved curated:", out, "rows:", len(df))
        return 0
    except Exception as e:
        log_path = log_error(CFG.logs_dir, "clean", e)
        print("Clean failed. log:", log_path)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
