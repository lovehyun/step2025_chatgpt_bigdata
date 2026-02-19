from pathlib import Path
import pandas as pd

from ch14_0_Config_common import CFG
from ch14_0_Utils_common import load_json, ensure_dir, now_iso, log_error, virtual_day_from_run

HIST_DAILY = Path("data/feature/history_daily.csv")
TOP_SELLERS = Path("data/feature/top_sellers.csv")

def main() -> int:
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")

    in_csv = CFG.curated_dir / vtag / "books.csv"
    ensure_dir(CFG.report_dir)

    try:
        if not in_csv.exists() or not HIST_DAILY.exists():
            return 0

        df = pd.read_csv(in_csv)
        df["sold_qty"] = pd.to_numeric(df.get("sold_qty"), errors="coerce").fillna(0).astype(int)
        df["stock_qty"] = pd.to_numeric(df.get("stock_qty"), errors="coerce").fillna(0).astype(int)

        total_sold = int(df["sold_qty"].sum())
        soldout_cnt = int((df["stock_qty"] <= 0).sum())

        hist7 = pd.read_csv(HIST_DAILY).tail(7)
        sold_trend = "up" if len(hist7) >= 2 and hist7["total_sold"].iloc[-1] > hist7["total_sold"].iloc[0] else "flat/down"

        top_md = "(top sellers not available yet)"
        if TOP_SELLERS.exists():
            top_md = pd.read_csv(TOP_SELLERS).head(10).to_markdown(index=False)

        md = f"""# Ops Report ({vtag})

- Generated at: {now_iso()}
- Total sold today: **{total_sold}**
- Sold-out items today: **{soldout_cnt}**
- Last-7-days sales trend: **{sold_trend}**

## Top sellers (cumulative)
{top_md}

## Notes (storytelling)
- The target site is fixed, so we created a **virtual operations layer**: sales reduce inventory, restock sometimes happens.
- Now we can analyze **time-series signals** (sales trend, sold-out count) and **stock depletion curves** for the top sellers.
- This is the key reason we add IO contracts and state: agents can be swapped as long as they keep the schema.
"""
        out = CFG.report_dir / f"{vtag}_ops.md"
        out.write_text(md, encoding="utf-8")
        print(f"[{now_iso()}] saved ops report:", out)
        return 0
    except Exception as e:
        lp = log_error(CFG.logs_dir, "ops_report", e)
        print("Ops report failed. log:", lp)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
