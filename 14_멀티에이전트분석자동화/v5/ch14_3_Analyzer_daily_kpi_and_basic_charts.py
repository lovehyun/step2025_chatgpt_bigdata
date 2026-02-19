import pandas as pd
import matplotlib.pyplot as plt

from ch14_0_Config_common import CFG
from ch14_0_Utils_common import load_json, ensure_dir, now_iso, log_error, virtual_day_from_run

def main() -> int:
    """(Analyzer) 일간 KPI를 계산하고 가격/평점 분포 차트를 저장합니다."""
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")

    in_csv = CFG.curated_dir / vtag / "books.csv"
    feat_dir = CFG.feature_dir / vtag
    ensure_dir(feat_dir)
    ensure_dir(CFG.fig_dir)

    try:
        if not in_csv.exists():
            return 0

        df = pd.read_csv(in_csv)
        df["price_gbp"] = pd.to_numeric(df["price_gbp"], errors="coerce")
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

        total = int(len(df))
        stats = pd.DataFrame([{
            "date": vdate.isoformat(),
            "page": int(df["page"].iloc[0]) if total else None,
            "total_books": total,
            "avg_price_gbp": round(float(df["price_gbp"].mean()),2) if total else 0,
            "median_price_gbp": round(float(df["price_gbp"].median()),2) if total else 0,
            "avg_rating": round(float(df["rating"].mean()),2) if total else 0,
            "high_rating_ratio": round(float((df["rating"] >= 4).mean()),4) if total else 0,
        }])
        out_stats = feat_dir / "daily_stats.csv"
        stats.to_csv(out_stats, index=False, encoding="utf-8-sig")

        plt.figure()
        plt.hist(df["price_gbp"].dropna(), bins=25)
        plt.title(f"Price Distribution ({vtag})")
        plt.xlabel("price_gbp")
        plt.ylabel("count")
        plt.savefig(CFG.fig_dir / f"{vtag}_price_dist.png", dpi=150, bbox_inches="tight")
        plt.close()

        vc = df["rating"].dropna().value_counts().sort_index()
        plt.figure()
        plt.bar(vc.index.astype(int).astype(str), vc.values)
        plt.title(f"Rating Distribution ({vtag})")
        plt.xlabel("rating")
        plt.ylabel("count")
        plt.savefig(CFG.fig_dir / f"{vtag}_rating_dist.png", dpi=150, bbox_inches="tight")
        plt.close()

        print(f"[{now_iso()}] saved:", out_stats)
        return 0
    except Exception as e:
        lp = log_error(CFG.logs_dir, "p1_analyze", e)
        print("Analyze failed. log:", lp)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
