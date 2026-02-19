# ch14_4_report.py
# Reporter Agent: feature + fig -> report(md)
#
# 목적(강의 관점):
# - 자동 리포트는 "문서 템플릿 + 채워 넣기"로 단순하게 만들 수 있습니다.
# - 인사이트는 (기본) 규칙 기반으로 3~5줄 생성합니다.
#   (확장) 이후 회차에서 LLM 호출로 대체/보강할 수 있습니다.
#
# 입력:
# - data/feature/VYYYY-MM-DD/kpi_snapshot.csv
# - data/feature/VYYYY-MM-DD/top_category.csv
# - fig/VYYYY-MM-DD_*.png
#
# 출력:
# - report/VYYYY-MM-DD_report.md
#
# 실행:
#   python ch14_4_report.py

from pathlib import Path
import pandas as pd

from ch14_0_config import CFG
from ch14_0_utils import ensure_dir, load_state, get_virtual_date, now_iso, log_error

TEMPLATE = """# Daily Report ({vtag})

- 데이터 소스: books.toscrape (or fallback)
- 생성일시: {generated_at}

## KPI (3줄)
- 총 도서 수: {total_books}
- 평균 가격(GBP): {avg_price_gbp} | 중앙값(GBP): {median_price_gbp}
- 평균 평점: {avg_rating} | 고평점 비율(rating≥4): {high_rating_ratio}

## 차트
![가격 분포](../fig/{vtag}_price_distribution.png)
![평점 분포](../fig/{vtag}_rating_distribution.png)

## Top Category (Top 5)
{top5_table}

## Insight (규칙 기반 자동 생성)
{insights}
"""

def make_insights(total, avg_price, med_price, avg_rating, high_ratio, top_cat):
    bullets = []
    # 1) 한 문장 요약
    bullets.append(f"- 한 문장 요약: 총 {total}권 기준, 평균 가격 {avg_price} GBP / 평균 평점 {avg_rating} 수준입니다.")

    # 2) 분포 힌트(평균 vs 중앙값)
    if abs(avg_price - med_price) >= 3:
        if avg_price > med_price:
            bullets.append("- 가격은 평균이 중앙값보다 높아, 일부 고가 도서가 평균을 끌어올리는 신호가 보입니다.")
        else:
            bullets.append("- 가격은 중앙값이 평균보다 높아, 일부 저가 도서가 평균을 낮추는 신호가 보입니다.")
    else:
        bullets.append("- 가격의 평균과 중앙값 차이가 크지 않아, 가격대가 비교적 고르게 섞여 있을 가능성이 있습니다.")

    # 3) 고평점 비율
    if high_ratio >= 0.55:
        bullets.append("- rating≥4 비율이 높아(0.55 이상), 상위 평점 도서 비중이 큰 편입니다.")
    elif high_ratio <= 0.35:
        bullets.append("- rating≥4 비율이 낮아(0.35 이하), 중·저평점 도서 비중이 큰 편입니다.")
    else:
        bullets.append("- rating≥4 비율이 중간대이며, 고평점/일반 도서가 혼재된 형태입니다.")

    # 4) 카테고리 주도
    if top_cat:
        bullets.append(f"- 최다 카테고리: **{top_cat}**가(이) 가장 많이 등장합니다.")

    return "\n".join(bullets)

def main() -> int:
    state = load_state(CFG.state_file)
    vdate = get_virtual_date(state)
    vtag = vdate.strftime("V%Y-%m-%d")

    feat_dir = CFG.feature_dir / vtag
    kpi_csv = feat_dir / "kpi_snapshot.csv"
    top_csv = feat_dir / "top_category.csv"

    ensure_dir(CFG.report_dir)

    try:
        kpi = pd.read_csv(kpi_csv).iloc[0].to_dict()
        top = pd.read_csv(top_csv).head(5)

        top5_table = top.to_markdown(index=False)
        top_cat = top.iloc[0]["category"] if len(top) else None

        insights = make_insights(
            int(kpi["total_books"]),
            float(kpi["avg_price_gbp"]),
            float(kpi["median_price_gbp"]),
            float(kpi["avg_rating"]),
            float(kpi["high_rating_ratio"]),
            top_cat,
        )

        md = TEMPLATE.format(
            vtag=vtag,
            generated_at=now_iso(),
            top5_table=top5_table,
            insights=insights,
            **kpi
        )

        out = CFG.report_dir / f"{vtag}_report.md"
        out.write_text(md, encoding="utf-8")
        print(f"[{now_iso()}] saved report:", out)
        return 0
    except Exception as e:
        log_path = log_error(CFG.logs_dir, "report", e)
        print("Report failed. log:", log_path)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
