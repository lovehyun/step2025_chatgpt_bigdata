from pathlib import Path
import pandas as pd

from agents.common.ch14_0_Config_common import CFG
from agents.common.ch14_0_Utils_common import load_json, ensure_dir, now_iso, virtual_day_from_run, log_event, log_exception

HIST_BASIC = Path("data/feature/history_basic_kpi.csv")

def main() -> int:
    """(Reporter/Part1) 일간 KPI 리포트를 작성합니다(아카이브 + daily 최신 파일)."""
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")

    step="reporter_p1"
    log_event(CFG.main_log_file, "INFO", step, "start", {"vtag": vtag})
    try:
        if not HIST_BASIC.exists():
            log_event(CFG.main_log_file, "WARN", step, "history missing - skip", {"path": str(HIST_BASIC)})
            return 0

        hist = pd.read_csv(HIST_BASIC).tail(1)
        if hist.empty:
            return 0

        row = hist.iloc[0].to_dict()
        ensure_dir(CFG.report_dir)

        archive_out = CFG.report_dir / f"{vtag}_daily_basic.md"
        daily_out = CFG.report_dir / "daily_basic.md"

        md = f"""# Daily Basic Report ({vtag})

- 생성일시(실제): {now_iso()}

## KPI
- 총 도서 수: {int(row.get('total_books', 0))}
- 평균 가격(GBP): {row.get('avg_price_gbp')}
- 중앙값 가격(GBP): {row.get('median_price_gbp')}
- 평균 평점: {row.get('avg_rating')}

## 차트
- 가격 분포: ../fig/{vtag}/price_distribution.png
- 평점 분포: ../fig/{vtag}/rating_distribution.png
"""
        archive_out.write_text(md, encoding="utf-8")
        daily_out.write_text(md, encoding="utf-8")

        log_event(CFG.main_log_file, "INFO", step, "success", {"archive": str(archive_out), "daily": str(daily_out)})
        return 0
    except Exception as e:
        log_exception(CFG.main_log_file, step, e)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
