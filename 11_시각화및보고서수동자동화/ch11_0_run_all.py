# ch11_0_run_all.py
# 11회차: (실습 편의용) KPI/그래프/보고서 레이아웃을 순서대로 실행
# ※ 파일 하나당 기능을 분리했기 때문에, 이 파일은 "오케스트레이션"만 담당합니다.

import subprocess
import sys

def run(cmd):
    print(">", " ".join(cmd))
    subprocess.check_call(cmd)

def main():
    py = sys.executable

    run([py, "ch11_1_kpi_snapshot.py", "--csv", "books_100.csv", "--out", "data/ch11_kpi_snapshot.csv"])
    run([py, "ch11_2_kpi_by_category.py", "--csv", "books_100.csv", "--out", "data/ch11_summary_by_category.csv"])

    run([py, "ch11_3_graph_price_distribution.py", "--csv", "books_100.csv", "--out", "fig/ch11_price_distribution.png"])
    run([py, "ch11_4_graph_category_top10.py", "--csv", "books_100.csv", "--out", "fig/ch11_category_top10.png"])
    run([py, "ch11_5_graph_rating_distribution.py", "--csv", "books_100.csv", "--out", "fig/ch11_rating_distribution.png"])

    run([py, "ch11_6_build_report_layout.py",
         "--kpi", "data/ch11_kpi_snapshot.csv",
         "--template", "report/ch11_report_template.md",
         "--out", "report/ch11_report.md"])

    print("DONE. open report/ch11_report.md")

if __name__ == "__main__":
    main()
