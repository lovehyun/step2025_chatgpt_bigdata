from pathlib import Path
import pandas as pd

from ch14_0_Config_common import CFG
from ch14_0_Utils_common import load_json, ensure_dir, now_iso, log_error, virtual_day_from_run

HIST_DAILY = Path("data/feature/history_daily.csv")
TOP_SELLERS = Path("data/feature/top_sellers.csv")

def main() -> int:
    """(Reporter) 운영 관점(판매/품절/추세/Top Seller) 요약 리포트를 작성합니다."""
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
        sold_trend = "증가" if len(hist7) >= 2 and hist7["total_sold"].iloc[-1] > hist7["total_sold"].iloc[0] else "유지/감소"

        top_md = "(Top Seller 데이터가 아직 없습니다)"
        if TOP_SELLERS.exists():
            top_md = pd.read_csv(TOP_SELLERS).head(10).to_markdown(index=False)

        md = f"""# Ops Report ({vtag})

- 생성일시: {now_iso()}
- 오늘 판매량(합계): **{total_sold}**
- 오늘 품절 도서 수: **{soldout_cnt}**
- 최근 7일 판매 추세: **{sold_trend}**

## 누적 Top Seller (판매량 기준)
{top_md}

## 시나리오 요약
- 고정된 샘플 서점 데이터를 대상으로, “판매/입고/재고” 변화를 시뮬레이션하여 운영 시계열 데이터를 만들었습니다.
- 이제 단순 스크랩이 아니라 “판매량/품절/재고 소진” 관점으로 지표를 뽑고 운영 리포트를 자동 생성할 수 있습니다.
"""
        out = CFG.report_dir / f"{vtag}_ops.md"
        out.write_text(md, encoding="utf-8")
        print(f"[{now_iso()}] saved ops report:", out)
        return 0
    except Exception as e:
        lp = log_error(CFG.logs_dir, "p2_report", e)
        print("Ops report failed. log:", lp)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
