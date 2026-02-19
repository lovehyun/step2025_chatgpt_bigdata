# ch12_7_build_report_md.py
# 12회차: KPI + 그래프 + Insight(JSON)을 합쳐 최종 보고서(MD) 생성
#
# 목적(강의자료 관점):
# - 12회차는 "한 번 실행하면 결과물이 파일로 떨어지는 경험"이 목표입니다(10회차 스타일).
# - Insight는 ch12_6에서 이미 생성했으므로, 여기서는 문서 합성(조립)만 수행합니다.
#
# 입력:
#   - data/ch12_kpi_snapshot.csv
#   - report/ch12_insight.json
#   - report/ch12_report_template.md
# 출력:
#   - report/ch12_report.md

import os
import json
import argparse
from datetime import datetime
import pandas as pd

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kpi", default="data/ch12_kpi_snapshot.csv")
    ap.add_argument("--insight", default="report/ch12_insight.json")
    ap.add_argument("--template", default="report/ch12_report_template.md")
    ap.add_argument("--out", default="report/ch12_report.md")
    ap.add_argument("--title", default="12회차: 자동 시각화+인사이트 1장 보고서(완전 자동화)")
    ap.add_argument("--period", default="(예) 2025-11")
    ap.add_argument("--source", default="books-to-scrape (books_100.csv)")
    args = ap.parse_args()

    ensure_dir(args.out)

    kpi = pd.read_csv(args.kpi).iloc[0].to_dict()
    ins = json.load(open(args.insight, "r", encoding="utf-8"))

    insights = ins.get("insights", [])
    one_line = ins.get("one_line_summary", "")

    bullets = ""
    for s in insights:
        if not s:
            continue
        bullets += f"- {s}\n"

    tpl = open(args.template, "r", encoding="utf-8").read()

    ctx = {
        "title": args.title,
        "period": args.period,
        "source": args.source,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "one_line_summary": one_line,
        "insight_bullets": bullets.strip(),
        **kpi,
    }

    md = tpl.format(**ctx)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(md)

    print("OK saved:", args.out)

if __name__ == "__main__":
    main()


# python ch12_7_build_report_md.py
