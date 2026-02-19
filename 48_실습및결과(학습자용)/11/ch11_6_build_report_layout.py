# ch11_6_build_report_layout.py
# 11회차: KPI 스냅샷 + 템플릿을 합쳐 "보고서 레이아웃 초안(MD)" 생성
#
# 목적:
# - 11회차의 핵심은 "레이아웃(뼈대)을 고정"하는 것입니다.
# - KPI(근거 숫자)와 차트(시각 근거)까지 자동으로 준비하고,
#   Insight(메시지-근거-액션) 문장 3~5개는 사람이 채우게 해서,
#   다음 12회차에서 API로 그 부분까지 자동화할 준비를 합니다.
#
# 입력:
#   - data/ch11_kpi_snapshot.csv
#   - report/ch11_report_template.md
# 출력:
#   - report/ch11_report.md

import os
import argparse
from datetime import datetime
import pandas as pd


def read_text(p: str) -> str:
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kpi", default="data/ch11_kpi_snapshot.csv")
    ap.add_argument("--template", default="report/ch11_report_template.md")
    ap.add_argument("--out", default="report/ch11_report.md")
    ap.add_argument("--title", default="11회차: 시각화 기반 1장 보고서(레이아웃 초안)")
    ap.add_argument("--period", default="(예) 2025-11")
    ap.add_argument("--source", default="books-to-scrape (books_100.csv)")
    args = ap.parse_args()

    ensure_dir(args.out)

    kpi_df = pd.read_csv(args.kpi)
    row = kpi_df.iloc[0].to_dict()

    ctx = {
        "title": args.title,
        "period": args.period,
        "source": args.source,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        **row,
        "insight_1": "여기에 핵심 메시지 1개를 작성합니다.",
        "insight_2": "여기에 수치/비교 근거를 붙여 메시지 1개를 작성합니다.",
        "insight_3": "여기에 실행 가능한 액션 1개를 작성합니다.",
    }

    tpl = read_text(args.template)
    out_md = tpl.format(**ctx)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(out_md)

    print("OK saved:", args.out)


if __name__ == "__main__":
    main()


# python ch11_6_build_report_layout.py --kpi data/ch11_kpi_snapshot.csv --template report/ch11_report_template.md --out report/ch11_report.md
