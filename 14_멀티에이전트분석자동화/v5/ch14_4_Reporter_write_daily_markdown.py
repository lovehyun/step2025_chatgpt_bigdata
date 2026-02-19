import pandas as pd
from ch14_0_Config_common import CFG
from ch14_0_Utils_common import load_json, ensure_dir, now_iso, log_error, virtual_day_from_run

def insight_from_kpi(s: dict) -> str:
    """(Reporter) KPI 딕셔너리를 3줄 인사이트(불릿)로 변환합니다."""
    return "\n".join([
        f"- 오늘 수집 도서 수: **{int(s['total_books'])}권**",
        f"- 평균 가격: **{s['avg_price_gbp']} GBP** (중앙값 {s['median_price_gbp']} GBP)",
        f"- 평균 평점: **{s['avg_rating']}** | 고평점 비율(>=4): **{s['high_rating_ratio']}**",
    ])

def main() -> int:
    """(Reporter) 분석 결과를 기반으로 Markdown 리포트를 저장합니다."""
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

- 생성일시: {now_iso()}
- 데이터 소스: books.toscrape (or offline fallback)

## KPI
- 총 도서 수: {s['total_books']}
- 평균 가격(GBP): {s['avg_price_gbp']} | 중앙값(GBP): {s['median_price_gbp']}
- 평균 평점: {s['avg_rating']} | 고평점 비율(>=4): {s['high_rating_ratio']}

## 차트
![가격 분포](../fig/{vtag}_price_dist.png)
![평점 분포](../fig/{vtag}_rating_dist.png)

## Insight (규칙 기반)
{insight_from_kpi(s)}
"""
        out.write_text(md, encoding="utf-8")
        print(f"[{now_iso()}] saved report:", out)
        return 0
    except Exception as e:
        lp = log_error(CFG.logs_dir, "p1_report", e)
        print("Report failed. log:", lp)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
