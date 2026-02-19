from pathlib import Path
import pandas as pd

from agents.common.ch14_0_Config_common import CFG
from agents.common.ch14_0_Utils_common import load_json, ensure_dir, now_iso, virtual_day_from_run, log_event, log_exception

HIST_DAILY = Path("data/feature/history_daily.csv")
TOP_SELLERS = Path("data/feature/top_sellers.csv")

def _trend_7d(hist: pd.DataFrame) -> str:
    """(목적) 최근 7일 판매 추세를 간단히(증가/감소/유지) 판단합니다."""
    if hist.empty or len(hist) < 2:
        return "데이터 부족"
    tail = hist.tail(7).copy()
    first = float(tail["total_sold"].iloc[0])
    last = float(tail["total_sold"].iloc[-1])
    if last > first:
        return "증가"
    if last < first:
        return "감소"
    return "유지"

def main() -> int:
    """(Reporter/Part2) 운영 관점(판매/품절/Top Seller) 리포트를 작성합니다(아카이브 + daily 최신)."""
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")

    step="reporter_p2_daily"
    log_event(CFG.main_log_file, "INFO", step, "start", {"vtag": vtag})
    try:
        if not HIST_DAILY.exists():
            log_event(CFG.main_log_file, "WARN", step, "history missing - skip", {"path": str(HIST_DAILY)})
            return 0

        hist = pd.read_csv(HIST_DAILY)
        today = hist.tail(1)
        if today.empty:
            return 0
        row = today.iloc[0].to_dict()

        trend = _trend_7d(hist)

        top_md = "(Top Seller 데이터가 아직 없습니다)"
        if TOP_SELLERS.exists():
            top_md = pd.read_csv(TOP_SELLERS).head(10).to_markdown(index=False)

        ensure_dir(CFG.report_dir)
        archive_md = CFG.report_dir / f"{vtag}_daily_ops.md"
        daily_md = CFG.report_dir / "daily_ops.md"

        content = f"""# Ops Report ({vtag})

- 생성일시(실제): {now_iso()}
- 오늘 판매량(합계): **{int(row.get('total_sold', 0))}**
- 오늘 품절 도서 수: **{int(row.get('soldout_count', 0))}**
- 최근 7일 판매 추세: **{trend}**

## 누적 Top Seller (판매량 기준)
{top_md}

## 그래프
- 판매량 시계열: ../fig/{vtag}/daily_total_sold.png
- 품절 수 시계열: ../fig/{vtag}/daily_soldout_count.png
- 재고 소진(선택 1~3권): ../fig/{vtag}/stock_depletion_top3.png

## 시나리오 요약
- fallback-first로 “페이지 수집”을 CSV chunk로 대체하여 안정적으로 운영 파이프라인을 검증했습니다.
- 판매/입고/재고 상태를 누적 관리해 시계열 KPI와 “재고 소진 곡선”을 생성했습니다.
"""
        archive_md.write_text(content, encoding="utf-8")
        daily_md.write_text(content, encoding="utf-8")

        log_event(CFG.main_log_file, "INFO", step, "success", {"archive": str(archive_md), "daily": str(daily_md)})
        print(f"[{now_iso()}] saved report(daily): {daily_md}")
        return 0
    except Exception as e:
        log_exception(CFG.main_log_file, step, e)
        raise

if __name__ == "__main__":
    raise SystemExit(main())
