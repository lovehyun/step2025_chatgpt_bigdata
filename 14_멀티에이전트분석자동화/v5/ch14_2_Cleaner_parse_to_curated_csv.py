import re
import numpy as np
import pandas as pd
from bs4 import BeautifulSoup

from ch14_0_Config_common import CFG
from ch14_0_Utils_common import (
    load_json, ensure_dir, now_iso, log_error,
    virtual_day_from_run, page_from_run
)

RATING_MAP = {"One":1,"Two":2,"Three":3,"Four":4,"Five":5}

def parse_list_page(html: str):
    """(Cleaner) 목록 페이지 HTML에서 도서 정보를 추출해 rows(list[dict])로 반환합니다."""
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("article.product_pod")
    rows = []
    for idx, c in enumerate(cards, start=1):
        a = c.select_one("h3 a")
        title = a.get("title", "") if a else ""
        href = a.get("href", "") if a else ""
        product_url = ("https://books.toscrape.com/catalogue/" + href.replace("../../../", "")) if href else ""

        price_txt = (c.select_one(".price_color") or {}).get_text(strip=True)
        price_num = re.sub(r"[^\d\.]", "", price_txt)
        price_gbp = float(price_num) if price_num else None

        rating_cls = (c.select_one("p.star-rating") or {}).get("class", [])
        rating_word = next((x for x in rating_cls if x in RATING_MAP), None)
        rating = RATING_MAP.get(rating_word) if rating_word else None

        rows.append({"rank": idx, "title": title, "price_gbp": price_gbp, "rating": rating, "product_url": product_url})
    return rows

def main() -> int:
    """(Cleaner) raw HTML을 curated CSV로 변환하고, 기본 재고(stock_qty)를 생성합니다."""
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")
    page_n = page_from_run(run_count, CFG.max_pages)

    raw_html = CFG.raw_dir / vtag / f"page-{page_n}.html"
    out_dir = CFG.curated_dir / vtag
    ensure_dir(out_dir)
    out_csv = out_dir / "books.csv"

    try:
        if raw_html.exists():
            html = raw_html.read_text(encoding="utf-8", errors="ignore")
            df = pd.DataFrame(parse_list_page(html))
            df.insert(0, "date", vdate.isoformat())
            df.insert(1, "page", page_n)
        else:
            if CFG.fallback_csv.exists():
                df = pd.read_csv(CFG.fallback_csv)
                if "title" not in df.columns:
                    df["title"] = df.get("name", "")
                if "price_gbp" not in df.columns:
                    df["price_gbp"] = pd.to_numeric(df.get("price"), errors="coerce")
                if "rating" not in df.columns:
                    df["rating"] = pd.to_numeric(df.get("rating"), errors="coerce")
                df = df[["title","price_gbp","rating"]].copy()
                df.insert(0, "date", vdate.isoformat())
                df.insert(1, "page", page_n)
                df.insert(2, "rank", range(1, len(df)+1))
                df["product_url"] = df["title"].fillna("").apply(lambda x: f"https://example.local/{abs(hash(x))%10**10}")
            else:
                return 0

        np.random.seed(42 + run_count)
        df["stock_qty"] = np.random.randint(10, 51, size=len(df))

        df = df[["date","page","rank","title","price_gbp","rating","stock_qty","product_url"]]
        df.to_csv(out_csv, index=False, encoding="utf-8-sig")
        print(f"[{now_iso()}] saved curated: {out_csv} rows={len(df)}")
        return 0
    except Exception as e:
        lp = log_error(CFG.logs_dir, "p1_clean", e)
        print("Clean failed. log:", lp)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
