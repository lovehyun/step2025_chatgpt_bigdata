from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

from ch14_0_Config_common import CFG
from ch14_0_Utils_common import (
    load_json, ensure_dir, now_iso, log_error, virtual_day_from_run
)

HIST_DAILY = Path("data/feature/history_daily.csv")
HIST_STOCK = Path("data/feature/history_product_stock.csv")
TOP_SELLERS = Path("data/feature/top_sellers.csv")

def append_rows(df_new: pd.DataFrame, path: Path):
    ensure_dir(path.parent)
    if path.exists():
        df_old = pd.read_csv(path)
        df = pd.concat([df_old, df_new], ignore_index=True)
    else:
        df = df_new
    df.to_csv(path, index=False, encoding="utf-8-sig")

def compute_top_sellers_from_inventory(inv_products: dict, topk: int = 20) -> pd.DataFrame:
    rows = []
    for url, v in inv_products.items():
        rows.append({
            "product_url": url,
            "sold_total": int(v.get("sold_total", 0)),
            "stock_now": int(v.get("stock", 0)),
        })
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    return df.sort_values("sold_total", ascending=False).head(topk).reset_index(drop=True)

def plot_stock_depletion_top3(hist_stock: pd.DataFrame, top_urls: list[str]):
    # stock depletion curve (line per product)
    plt.figure()
    for u in top_urls:
        tmp = hist_stock[hist_stock["product_url"] == u].copy()
        tmp = tmp.sort_values("date")
        if tmp.empty:
            continue
        label = tmp["title"].iloc[-1] if "title" in tmp.columns else u[-10:]
        plt.plot(pd.to_datetime(tmp["date"]), tmp["stock_qty"], label=label)
    plt.title("Stock Depletion Curves (Top 3 Sellers)")
    plt.xlabel("date")
    plt.ylabel("stock_qty")
    plt.legend()
    out = CFG.fig_dir / "stock_depletion_top3.png"
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    return out

def main() -> int:
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")

    in_csv = CFG.curated_dir / vtag / "books.csv"
    ensure_dir(CFG.feature_dir)
    ensure_dir(CFG.fig_dir)

    try:
        if not in_csv.exists():
            return 0

        df = pd.read_csv(in_csv)
        df["sold_qty"] = pd.to_numeric(df.get("sold_qty"), errors="coerce").fillna(0).astype(int)
        df["stock_qty"] = pd.to_numeric(df.get("stock_qty"), errors="coerce").fillna(0).astype(int)

        # 1) Daily history
        daily = pd.DataFrame([{
            "date": vdate.isoformat(),
            "total_books": int(len(df)),
            "total_sold": int(df["sold_qty"].sum()),
            "soldout_count": int((df["stock_qty"] <= 0).sum()),
        }])
        append_rows(daily, HIST_DAILY)

        # 2) Product stock history (for depletion curves)
        stock_hist_today = df[["date","product_url","title","sold_qty","stock_qty"]].copy()
        append_rows(stock_hist_today, HIST_STOCK)

        # 3) Top sellers from inventory state (cumulative)
        inv = load_json(CFG.inventory_file, {"products": {}})
        top_df = compute_top_sellers_from_inventory(inv.get("products", {}), topk=50)
        if not top_df.empty:
            # enrich with latest title if available
            latest_titles = df[["product_url","title"]].drop_duplicates("product_url")
            top_df = top_df.merge(latest_titles, on="product_url", how="left")
        top_df.to_csv(TOP_SELLERS, index=False, encoding="utf-8-sig")

        # 4) Time-series plots
        hist = pd.read_csv(HIST_DAILY)
        hist["date"] = pd.to_datetime(hist["date"])

        plt.figure()
        plt.plot(hist["date"], hist["total_sold"])
        plt.title("Daily Total Sold (Virtual Days)")
        plt.xlabel("date")
        plt.ylabel("total_sold")
        plt.savefig(CFG.fig_dir / "daily_total_sold.png", dpi=150, bbox_inches="tight")
        plt.close()

        plt.figure()
        plt.plot(hist["date"], hist["soldout_count"])
        plt.title("Daily Sold-out Count (Virtual Days)")
        plt.xlabel("date")
        plt.ylabel("soldout_count")
        plt.savefig(CFG.fig_dir / "daily_soldout_count.png", dpi=150, bbox_inches="tight")
        plt.close()

        # 5) Stock depletion curves for selected 1~3 books:
        # By default: pick top-3 sellers from inventory.
        if not top_df.empty:
            top_urls = top_df.head(3)["product_url"].tolist()
            hist_stock = pd.read_csv(HIST_STOCK)
            plot_stock_depletion_top3(hist_stock, top_urls)

        print(f"[{now_iso()}] updated ops features: {HIST_DAILY}, {HIST_STOCK}, {TOP_SELLERS}")
        return 0
    except Exception as e:
        lp = log_error(CFG.logs_dir, "ops_analyze", e)
        print("Ops analyze failed. log:", lp)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
