# ch14_13_Analyzer_timeseries_topN_and_depletion_graphs.py
# (Analyzer/Part2) 판매/품절/TopN/재고소진 그래프와 히스토리를 생성합니다.
# 입력: data/curated/VYYYY-MM-DD/books_ops.csv
# 출력:
#  - data/feature/history_daily.csv (누적)
#  - data/feature/history_product_stock.csv (누적)
#  - data/feature/top_sellers.csv (최신 덮어쓰기)
#  - fig/ : 최신 덮어쓰기 + fig/VYYYY-MM-DD/ 누적(동일 파일명)

from __future__ import annotations

from pathlib import Path
import argparse
import pandas as pd

from agents.common.ch14_0_Config_common import CFG
from agents.common.ch14_0_Utils_common import (
    load_json, ensure_dir, now_iso, virtual_day_from_run, log_event, log_exception, save_fig_dual
)

HIST_DAILY = Path("data/feature/history_daily.csv")
HIST_STOCK = Path("data/feature/history_product_stock.csv")
TOP_SELLERS = Path("data/feature/top_sellers.csv")


def append_rows(df_new: pd.DataFrame, path: Path) -> None:
    """누적 CSV(history)에 오늘 데이터를 append 저장합니다."""
    ensure_dir(path.parent)
    if path.exists():
        df_old = pd.read_csv(path)
        df = pd.concat([df_old, df_new], ignore_index=True)
    else:
        df = df_new
    df.to_csv(path, index=False, encoding="utf-8-sig", float_format="%.3f")


def compute_top_sellers(inv_products: dict, topk: int = 10) -> pd.DataFrame:
    rows = []
    for url, v in inv_products.items():
        rows.append({
            "product_url": url,
            "sold_total": int(v.get("sold_total", 0)),
            "stock_now": int(v.get("stock", 0)),
            "title": v.get("title") or "Unknown Title",
        })
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    return df.sort_values("sold_total", ascending=False).head(topk).reset_index(drop=True)


def plot_line_dual(x, y, title: str, xlabel: str, ylabel: str, vfig_dir: Path, vtag: str, filename: str) -> bool:
    try:
        import matplotlib.pyplot as plt
    except Exception:
        return False

    plt.figure()
    plt.plot(x, y)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    save_fig_dual(vfig_dir, vtag, filename, filename)
    plt.close()
    return True


def plot_stock_trend_dual(hist_stock: pd.DataFrame, selected_urls: list[str], vfig_dir: Path, vtag: str, filename: str) -> bool:
    try:
        import matplotlib.pyplot as plt
    except Exception:
        return False

    if hist_stock.empty or not selected_urls:
        return False

    hs = hist_stock.copy()
    hs["date"] = pd.to_datetime(hs["date"], errors="coerce")
    hs = hs.dropna(subset=["date"])

    plt.figure()
    for url in selected_urls:
        d = hs[hs["product_url"] == url].sort_values("date")
        if d.empty:
            continue

        title = ""
        if "title" in d.columns:
            tser = d["title"].dropna().astype(str)
            title = tser.iloc[-1].strip() if len(tser) else ""

        label = (title[:25] + "…") if title and len(title) > 25 else (title or url[-6:])
        plt.plot(d["date"], d["stock_now"], label=label)

    plt.title("Stock Trend (sample 3 products)")
    plt.xlabel("date")
    plt.ylabel("stock_now")
    plt.xticks(rotation=45, ha="right")
    plt.legend()
    plt.tight_layout()
    save_fig_dual(vfig_dir, vtag, filename, filename)
    plt.close()
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-plots", action="store_true", help="그래프 생성 생략(기본: 생성)")
    args = ap.parse_args()

    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state.get("run_count", 0))
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")

    in_csv = CFG.curated_dir / vtag / "books_ops.csv"
    ensure_dir(CFG.feature_dir)
    ensure_dir(CFG.fig_dir)
    vfig_dir = CFG.fig_dir / vtag
    ensure_dir(vfig_dir)

    step = "analyzer_p2"
    log_event(CFG.main_log_file, "INFO", step, "start", {"input": str(in_csv), "vtag": vtag})

    try:
        if not in_csv.exists():
            log_event(CFG.main_log_file, "WARN", step, "input missing - skip", {"input": str(in_csv)})
            print(f"[{now_iso()}] (skip) missing input: {in_csv}")
            return 0

        df = pd.read_csv(in_csv)
        df["sold_qty"] = pd.to_numeric(df.get("sold_qty"), errors="coerce").fillna(0).astype(int)
        df["stock_qty"] = pd.to_numeric(df.get("stock_qty"), errors="coerce").fillna(0).astype(int)
        if "date" not in df.columns:
            df["date"] = vdate.strftime("%Y-%m-%d")

        daily = pd.DataFrame([{
            "date": vdate.strftime("%Y-%m-%d"),
            "total_books": int(len(df)),
            "total_sold": int(df["sold_qty"].sum()),
            "soldout_count": int((df["stock_qty"] <= 0).sum()),
        }])
        append_rows(daily, HIST_DAILY)
        vfeature_dir = CFG.feature_dir / vtag
        ensure_dir(vfeature_dir)
        daily.to_csv(vfeature_dir / "daily_kpi_today.csv", index=False, encoding="utf-8-sig", float_format="%.3f")


        stock_today = df[["date", "product_url", "title", "sold_qty", "stock_qty"]].copy()
        stock_today = stock_today.rename(columns={"stock_qty": "stock_now"})
        append_rows(stock_today, HIST_STOCK)
        stock_today.to_csv(vfeature_dir / "product_stock_today.csv", index=False, encoding="utf-8-sig", float_format="%.3f")


        inv = load_json(CFG.inventory_state_file, {"products": {}})
        top_df = compute_top_sellers(inv.get("products", {}), topk=50)

        if not top_df.empty:
            latest_titles = df[["product_url", "title"]].drop_duplicates("product_url")
            top_df = top_df.merge(latest_titles, on="product_url", how="left", suffixes=("", "_latest"))
            top_df["title"] = top_df["title"].fillna(top_df["title_latest"]).fillna("Unknown Title")
            if "title_latest" in top_df.columns:
                top_df = top_df.drop(columns=["title_latest"])

        ensure_dir(TOP_SELLERS.parent)
        top_df.to_csv(TOP_SELLERS, index=False, encoding="utf-8-sig")
        top_df.to_csv(vfeature_dir / "top_sellers_today.csv", index=False, encoding="utf-8-sig")

        plotted = False
        if not args.no_plots:
            hist = pd.read_csv(HIST_DAILY)
            hist["date"] = pd.to_datetime(hist["date"], errors="coerce")
            hist = hist.dropna(subset=["date"]).sort_values("date")

            ok1 = plot_line_dual(hist["date"], hist["total_sold"],
                                 "Daily Total Sold (Virtual Days)", "date", "total_sold",
                                 vfig_dir, vtag, "daily_total_sold.png")
            ok2 = plot_line_dual(hist["date"], hist["soldout_count"],
                                 "Daily Sold-out Count (Virtual Days)", "date", "soldout_count",
                                 vfig_dir, vtag, "daily_soldout_count.png")

            hs = pd.read_csv(HIST_STOCK) if HIST_STOCK.exists() else pd.DataFrame()
            ok3 = False
            if not hs.empty:
                # 샘플 3개 선택: (1) top_df 상위 -> (2) 부족하면 최근 기록에서 보강
                selected = []
                if not top_df.empty:
                    selected = top_df["product_url"].head(3).tolist()
                if len(selected) < 3:
                    latest = hs.sort_values(["date"]).drop_duplicates("product_url", keep="last")
                    for u in latest["product_url"].tolist():
                        if u not in selected:
                            selected.append(u)
                        if len(selected) >= 3:
                            break

                ok3 = plot_stock_trend_dual(hs, selected[:3], vfig_dir, vtag, "stock_trend.png")

            plotted = bool(ok1 or ok2 or ok3)

        log_event(CFG.main_log_file, "INFO", step, "success", {
            "hist_daily": str(HIST_DAILY),
            "hist_stock": str(HIST_STOCK),
            "top": str(TOP_SELLERS),
            "fig_vdir": str(vfig_dir),
            "plots": bool(plotted),
        })
        print(f"[{now_iso()}] saved features: history_daily/history_product_stock/top_sellers (plots={plotted})")
        return 0

    except Exception as e:
        log_exception(CFG.main_log_file, step, e)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
