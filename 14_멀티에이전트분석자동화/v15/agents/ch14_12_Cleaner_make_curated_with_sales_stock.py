# ch14_12_Cleaner_make_curated_with_sales_stock.py
# (Cleaner/Part2) 하루 판매/재고 변화를 반영한 books_ops.csv 생성
# 입력: data/curated/VYYYY-MM-DD/books.csv (Part1 결과)
# 출력: data/curated/VYYYY-MM-DD/books_ops.csv

from __future__ import annotations

import pandas as pd

from agents.common.ch14_0_Config_common import CFG
from agents.common.ch14_0_Utils_common import load_json, save_json, ensure_dir, now_iso, virtual_day_from_run, log_event, log_exception


def ensure_product(inv_products: dict, url: str, title: str) -> None:
    if url not in inv_products:
        inv_products[url] = {"stock": 0, "sold_total": 0, "title": title or "Unknown Title"}
    if title and isinstance(title, str) and title.strip():
        inv_products[url]["title"] = title.strip()


def apply_sales_and_restock(inv_products: dict, url: str, title: str) -> tuple[int, int]:
    """(목적) 하루 판매/입고를 반영해 (sold_qty, stock_now)를 반환합니다."""
    import random
    ensure_product(inv_products, url, title)

    cur = int(inv_products[url].get("stock", 0))
    sold = random.randint(0, 5)
    restock = random.randint(0, 3)

    new_stock = max(0, cur - sold) + restock
    inv_products[url]["stock"] = int(new_stock)
    inv_products[url]["sold_total"] = int(inv_products[url].get("sold_total", 0)) + int(sold)
    return int(sold), int(new_stock)


def main() -> int:
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state.get("run_count", 0))
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")

    step = "cleaner_p2"
    in_csv = CFG.curated_dir / vtag / "books.csv"
    out_csv = CFG.curated_dir / vtag / "books_ops.csv"

    log_event(CFG.main_log_file, "INFO", step, "start", {"input": str(in_csv), "vtag": vtag})
    try:
        if not in_csv.exists():
            log_event(CFG.main_log_file, "WARN", step, "missing input - skip", {"input": str(in_csv)})
            print(f"[{now_iso()}] (skip) missing input: {in_csv}")
            return 0

        df = pd.read_csv(in_csv)
        if "title" not in df.columns:
            df["title"] = "Unknown Title"
        if "product_url" not in df.columns:
            raise ValueError("books.csv must contain product_url column")

        inv = load_json(CFG.inventory_state_file, {"products": {}})
        products = inv.get("products", {})

        sold_list = []
        stock_list = []

        for _, r in df.iterrows():
            url = str(r.get("product_url", "")).strip()
            title = str(r.get("title", "")).strip()
            sold, stock = apply_sales_and_restock(products, url, title)
            sold_list.append(sold)
            stock_list.append(stock)

        df["sold_qty"] = sold_list
        df["stock_qty"] = stock_list
        df["date"] = vdate.strftime("%Y-%m-%d")

        ensure_dir(out_csv.parent)
        df.to_csv(out_csv, index=False, encoding="utf-8-sig")

        inv["products"] = products
        save_json(CFG.inventory_state_file, inv)

        print(f"[{now_iso()}] saved curated(ops): {out_csv} rows={len(df)}")
        log_event(CFG.main_log_file, "INFO", step, "success", {"saved": str(out_csv), "rows": int(len(df))})
        return 0
    except Exception as e:
        log_exception(CFG.main_log_file, step, e)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
