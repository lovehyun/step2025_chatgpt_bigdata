import re
import pandas as pd
from bs4 import BeautifulSoup

from ch14_0_Config_common import CFG
from ch14_0_Utils_common import (
    load_json, save_json, ensure_dir, now_iso, log_error,
    virtual_day_from_run, page_from_run
)
from ch14_p2_1_InventoryEngine_stateful_sales_sim import InventoryEngine

RATING_MAP = {"One":1,"Two":2,"Three":3,"Four":4,"Five":5}

def parse_list_page(html: str):
    """(Cleaner) 목록 페이지 HTML에서 도서 정보를 추출합니다(Part 2도 동일 파싱)."""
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
    """(Cleaner) 재고 상태를 누적 업데이트하며 sold_qty/stock_qty를 포함한 curated CSV를 생성합니다."""
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")
    page_n = page_from_run(run_count, CFG.max_pages)

    raw_html = CFG.raw_dir / vtag / f"page-{page_n}.html"
    out_dir = CFG.curated_dir / vtag
    ensure_dir(out_dir)
    out_csv = out_dir / "books.csv"

    inv = load_json(CFG.inventory_file, {"products": {}})
    engine = InventoryEngine(inv["products"], seed=2025 + run_count)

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

        sold_list, stock_list = [], []
        for _, r in df.iterrows():
            url = str(r.get("product_url",""))
            rating = r.get("rating", None)
            sold, stock = engine.simulate_day(url, rating if pd.notna(rating) else None)
            sold_list.append(int(sold))
            stock_list.append(int(stock))

        df["sold_qty"] = sold_list
        df["stock_qty"] = stock_list

        save_json(CFG.inventory_file, inv)

        df = df[["date","page","rank","title","price_gbp","rating","sold_qty","stock_qty","product_url"]]
        df.to_csv(out_csv, index=False, encoding="utf-8-sig")
        print(f"[{now_iso()}] saved curated(ops): {out_csv} rows={len(df)}")
        return 0
    except Exception as e:
        lp = log_error(CFG.logs_dir, "p2_clean", e)
        print("Ops clean failed. log:", lp)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
