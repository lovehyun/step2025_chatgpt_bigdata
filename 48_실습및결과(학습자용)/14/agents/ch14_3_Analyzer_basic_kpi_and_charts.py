from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

from agents.common.ch14_0_Config_common import CFG
from agents.common.ch14_0_Utils_common import (
    load_json, ensure_dir, now_iso, virtual_day_from_run, log_event, log_exception
)

HIST_BASIC = Path("data/feature/history_basic_kpi.csv")

def append_rows(df_new: pd.DataFrame, path: Path):
    """(목적) 누적 CSV(history)에 오늘 KPI를 append 저장합니다."""
    ensure_dir(path.parent)
    if path.exists():
        df_old = pd.read_csv(path)
        df = pd.concat([df_old, df_new], ignore_index=True)
    else:
        df = df_new
    df.to_csv(path, index=False, encoding="utf-8-sig", float_format="%.3f")

def save_fig_dual(fig_path_archive: Path, fig_path_latest: Path):
    """(목적) 그래프를 날짜 아카이브/최신(latest) 파일로 둘 다 저장합니다."""
    plt.savefig(fig_path_archive, dpi=150, bbox_inches="tight")
    plt.savefig(fig_path_latest, dpi=150, bbox_inches="tight")

def main() -> int:
    """(Analyzer/Part1) 가격/평점 KPI와 분포 그래프를 생성합니다."""
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")

    in_csv = CFG.curated_dir / vtag / "books.csv"
    ensure_dir(CFG.feature_dir)
    ensure_dir(CFG.fig_dir)
    vfig_dir = CFG.fig_dir / vtag
    ensure_dir(vfig_dir)

    step="analyzer_p1"
    log_event(CFG.main_log_file, "INFO", step, "start", {"input": str(in_csv)})
    try:
        if not in_csv.exists():
            log_event(CFG.main_log_file, "WARN", step, "input missing - skip", {"input": str(in_csv)})
            return 0

        df = pd.read_csv(in_csv)
        df["price_gbp"] = pd.to_numeric(df.get("price_gbp"), errors="coerce")
        df["rating"] = pd.to_numeric(df.get("rating"), errors="coerce")

        kpi = pd.DataFrame([{
            "date": vdate.isoformat(),
            "total_books": int(len(df)),
            "avg_price_gbp": float(df["price_gbp"].mean()) if df["price_gbp"].notna().any() else None,
            "median_price_gbp": float(df["price_gbp"].median()) if df["price_gbp"].notna().any() else None,
            "avg_rating": float(df["rating"].mean()) if df["rating"].notna().any() else None,
        }])
        
        # 오늘 KPI 스냅샷을 feature/VYYYY-MM-DD/에도 저장하여
        # raw -> curated -> feature -> report 흐름을 폴더 구조로 확인할 수 있게 합니다.
        vfeature_dir = CFG.feature_dir / vtag
        ensure_dir(vfeature_dir)
        kpi_today_out = vfeature_dir / "basic_kpi_today.csv"
        kpi.to_csv(kpi_today_out, index=False, encoding="utf-8-sig", float_format="%.3f")
        append_rows(kpi, HIST_BASIC)

        # 가격 분포
        plt.figure()
        s = df["price_gbp"].dropna()
        if len(s):
            plt.hist(s, bins=20)
        plt.title("Price Distribution (GBP)")
        plt.xlabel("price_gbp")
        plt.ylabel("count")
        save_fig_dual(vfig_dir / "price_distribution.png", CFG.fig_dir / "daily_price_distribution.png")
        plt.close()

        # 평점 분포
        plt.figure()
        r = df["rating"].dropna()
        if len(r):
            plt.hist(r, bins=range(1, 8))
        plt.title("Rating Distribution")
        plt.xlabel("rating")
        plt.ylabel("count")
        save_fig_dual(vfig_dir / "rating_distribution.png", CFG.fig_dir / "daily_rating_distribution.png")
        plt.close()

        log_event(CFG.main_log_file, "INFO", step, "success", {"updated": str(HIST_BASIC), "fig_dir": str(vfig_dir)})
        return 0
    except Exception as e:
        log_exception(CFG.main_log_file, step, e)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
