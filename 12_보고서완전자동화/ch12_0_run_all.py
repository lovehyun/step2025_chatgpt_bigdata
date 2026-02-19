# pip install reportlab (최종 md를 pdf로 변환)

# ch12_0_run_all.py
# 12회차: 전체 파이프라인 1회 실행
#
# 목적:
# - 12회차는 "한 번 실행 → 테이블/그래프/인사이트/보고서(md)/PDF"까지 끝내는 자동화 경험이 핵심입니다.
# - 각 파일은 단일 기능만 담당하고, 이 파일은 실행 순서만 관리합니다(오케스트레이션 전용).

import subprocess
import sys

def run(cmd):
    print(">", " ".join(cmd))
    subprocess.check_call(cmd)

def main():
    py = sys.executable

    run([py, "ch12_1_kpi_snapshot.py", "--csv", "books_100.csv", "--out", "data/ch12_kpi_snapshot.csv"])
    run([py, "ch12_2_kpi_by_category.py", "--csv", "books_100.csv", "--out", "data/ch12_summary_by_category.csv"])

    run([py, "ch12_3_graph_price_distribution.py", "--csv", "books_100.csv", "--out", "fig/ch12_price_distribution.png"])
    run([py, "ch12_4_graph_category_top10.py", "--summary", "data/ch12_summary_by_category.csv", "--out", "fig/ch12_category_top10.png"])
    run([py, "ch12_5_graph_rating_distribution.py", "--csv", "books_100.csv", "--out", "fig/ch12_rating_distribution.png"])

    # Insight는 API 키가 필요합니다(OPENAI_API_KEY)
    run([py, "ch12_6_generate_insight_api.py"])

    run([py, "ch12_7_build_report_md.py",
         "--kpi", "data/ch12_kpi_snapshot.csv",
         "--insight", "report/ch12_insight.json",
         "--template", "report/ch12_report_template.md",
         "--out", "report/ch12_report.md"])

    # run([py, "ch12_8_md_to_pdf.py", "--md", "report/ch12_report.md", "--out", "report/ch12_report.pdf"])
    run([py, "ch12_8_md_to_pdf2_korfont.py", "--md", "report/ch12_report.md", "--out", "report/ch12_report.pdf"])

    print("DONE.")
    print("- MD : report/ch12_report.md")
    print("- PDF: report/ch12_report.pdf")

if __name__ == "__main__":
    main()
