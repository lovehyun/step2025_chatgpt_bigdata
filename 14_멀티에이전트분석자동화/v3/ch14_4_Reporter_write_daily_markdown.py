import pandas as pd
from ch14_0_Config_common import CFG
from ch14_0_Utils_common import load_json, ensure_dir, now_iso, log_error, virtual_day_from_run

def insight_from_kpi(s: dict) -> str:
    return "\n".join([
        f"- Total books collected today: **{int(s['total_books'])}**",
        f"- Avg price: **{s['avg_price_gbp']} GBP** (median {s['median_price_gbp']} GBP)",
        f"- Avg rating: **{s['avg_rating']}** | High-rating share (>=4): **{s['high_rating_ratio']}**",
    ])

def main() -> int:
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")

    feat = CFG.feature_dir / vtag / "daily_stats.csv"
    ensure_dir(CFG.report_dir)
    out = CFG.report_dir / f"{vtag}_report.md"

    try:
        if not feat.exists():
            return 0
        s = pd.read_csv(feat).iloc[0].to_dict()
        md = f"""# Daily Report ({vtag})

- Generated at: {now_iso()}
- Source: books.toscrape (or offline fallback)

## KPI
- Total books: {s['total_books']}
- Avg price (GBP): {s['avg_price_gbp']} | Median (GBP): {s['median_price_gbp']}
- Avg rating: {s['avg_rating']} | High-rating share (>=4): {s['high_rating_ratio']}

## Charts
![Price](../fig/{vtag}_price_dist.png)
![Rating](../fig/{vtag}_rating_dist.png)

## Insight (rule-based)
{insight_from_kpi(s)}
"""
        out.write_text(md, encoding="utf-8")
        print(f"[{now_iso()}] saved report:", out)
        return 0
    except Exception as e:
        lp = log_error(CFG.logs_dir, "baseline_report", e)
        print("Report failed. log:", lp)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
