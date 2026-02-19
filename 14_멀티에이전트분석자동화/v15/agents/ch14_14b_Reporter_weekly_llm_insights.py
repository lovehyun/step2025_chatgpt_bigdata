import os
from pathlib import Path
import pandas as pd

from agents.common.ch14_0_Config_common import CFG
from agents.common.ch14_0_Utils_common import (
    load_json, ensure_dir, now_iso, virtual_day_from_run, log_event, log_exception
)

HIST_DAILY = Path("data/feature/history_daily.csv")
TOP_SELLERS = Path("data/feature/top_sellers.csv")

def _build_week_window(run_count: int) -> tuple[int, int]:
    """(목적) 현재 run_count 기준으로 최근 7일(가상일) 윈도우를 계산합니다."""
    end = run_count
    start = max(0, end - 6)
    return start, end

def _week_label(start_date: str, run_count: int) -> str:
    """(목적) 주간 리포트 파일명 라벨(VYYYY-MM-DD~VYYYY-MM-DD)을 생성합니다."""
    s, e = _build_week_window(run_count)
    d1 = virtual_day_from_run(start_date, s).strftime("V%Y-%m-%d")
    d2 = virtual_day_from_run(start_date, e).strftime("V%Y-%m-%d")
    return f"{d1}_to_{d2}"

def _summarize_week(hist7: pd.DataFrame) -> dict:
    """(목적) 최근 7일 KPI를 요약(합계/평균/추세)합니다."""
    hist7 = hist7.copy()
    total_sold_sum = int(hist7["total_sold"].sum())
    soldout_avg = float(hist7["soldout_count"].mean()) if len(hist7) else 0.0
    books_avg = float(hist7["total_books"].mean()) if len(hist7) else 0.0

    trend = "flat"
    if len(hist7) >= 2:
        first = float(hist7["total_sold"].iloc[0])
        last = float(hist7["total_sold"].iloc[-1])
        trend = "up" if last > first else ("down" if last < first else "flat")

    peak_day = None
    if len(hist7):
        peak_idx = hist7["total_sold"].astype(float).idxmax()
        peak_day = str(hist7.loc[peak_idx, "date"])

    return {
        "total_sold_sum": total_sold_sum,
        "avg_soldout_count": round(soldout_avg, 2),
        "avg_books": round(books_avg, 2),
        "sold_trend": trend,
        "peak_sold_day": peak_day,
        "daily_table_markdown": hist7.to_markdown(index=False),
    }

def _call_llm(prompt: str) -> str:
    """(목적) OpenAI API를 호출해 주간 인사이트 텍스트를 생성합니다(실패 시 빈 문자열)."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return ""

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"

        resp = client.chat.completions.create(
            model=model,
            temperature=0.2,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "당신은 데이터 분석 리포트 작성자입니다. "
                        "주어진 7일치 요약/표를 근거로, 과장 없이 관찰 가능한 인사이트를 한국어로 작성하세요. "
                        "형식은 (1) 한 문장 요약, (2) 핵심 포인트 3개 불릿, (3) 다음 액션 1개 제안 순서로 작성하세요."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception:
        return ""

def main() -> int:
    """(Reporter/Part2) 7일마다 주간 운영 리포트를 생성하고 LLM 인사이트를 포함합니다(아카이브 + daily 최신)."""
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])

    # 7일마다(0~6, 7~13...) 마지막 날에 생성
    if run_count % 7 != 6:
        return 0

    step="reporter_weekly"
    log_event(CFG.main_log_file, "INFO", step, "start", {"run_count": run_count})
    try:
        if not HIST_DAILY.exists():
            log_event(CFG.main_log_file, "WARN", step, "history missing - skip", {"path": str(HIST_DAILY)})
            return 0

        hist = pd.read_csv(HIST_DAILY)
        if hist.empty:
            return 0

        start, end = _build_week_window(run_count)
        d1 = virtual_day_from_run(CFG.start_date, start).isoformat()
        d2 = virtual_day_from_run(CFG.start_date, end).isoformat()
        hist7 = hist[(hist["date"] >= d1) & (hist["date"] <= d2)].copy()
        if hist7.empty:
            return 0

        summary = _summarize_week(hist7)

        top_md = "(Top Seller 데이터가 아직 없습니다)"
        if TOP_SELLERS.exists():
            top_md = pd.read_csv(TOP_SELLERS).head(10).to_markdown(index=False)

        week_label = _week_label(CFG.start_date, run_count)
        ensure_dir(CFG.report_dir)

        archive_out = CFG.report_dir / f"{week_label}_weekly_ops.md"
        daily_out = CFG.report_dir / "daily_weekly_ops.md"

        prompt = f"""
[주간 KPI 요약]
- 기간(가상일): {week_label}
- 총 판매량 합계: {summary['total_sold_sum']}
- 평균 품절 도서 수: {summary['avg_soldout_count']}
- 평균 수집 도서 수: {summary['avg_books']}
- 판매 추세: {summary['sold_trend']}
- 최고 판매일: {summary['peak_sold_day']}

[일자별 표]
{summary['daily_table_markdown']}

[Top Seller (누적)]
{top_md}

요구사항:
- 근거 없는 추측 금지(표/요약에서 보이는 내용만)
- 문장 길이는 짧게, 불릿은 간결하게
"""

        llm_text = _call_llm(prompt)
        llm_block = llm_text if llm_text else "(OPENAI_API_KEY 미설정 또는 호출 실패로 LLM 인사이트 생략)"

        content = f"""# Weekly Ops Report ({week_label})

- 생성일시(실제): {now_iso()}
- 생성 트리거: 가상일 7일 단위(run_count % 7 == 6)

## 7일 요약(규칙 기반)
- 총 판매량 합계: **{summary['total_sold_sum']}**
- 평균 품절 도서 수: **{summary['avg_soldout_count']}**
- 평균 수집 도서 수: **{summary['avg_books']}**
- 판매 추세(첫날→마지막날): **{summary['sold_trend']}**
- 최고 판매일: **{summary['peak_sold_day']}**

## 일자별 KPI 표
{summary['daily_table_markdown']}

## 누적 Top Seller (판매량 기준)
{top_md}

## Insight (LLM)
{llm_block}
"""
        archive_out.write_text(content, encoding="utf-8")
        daily_out.write_text(content, encoding="utf-8")
        log_event(CFG.main_log_file, "INFO", step, "success", {"archive": str(archive_out), "daily": str(daily_out)})
        print(f"[{now_iso()}] saved report(weekly): {daily_out}")
        return 0
    except Exception as e:
        log_exception(CFG.main_log_file, step, e)
        raise

if __name__ == "__main__":
    raise SystemExit(main())
