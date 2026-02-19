# ch14_0_config.py
# 14회차: 멀티 에이전트(역할 분리) 자동화 실습용 설정
#
# 포인트:
# - "입/출력 계약(IO Contract)"을 여기서 고정합니다.
# - 각 에이전트 파일은 이 설정을 import 해서 동일한 경로/파일명을 사용합니다.

from dataclasses import dataclass
from pathlib import Path

@dataclass
class Config:
    # 크롤링 대상(books.toscrape)
    base_url: str = "https://books.toscrape.com/catalogue/page-{}.html"
    pages: int = 2  # 너무 어렵지 않게: 1~3 페이지 정도 권장

    # "가상 일자" 리듬: 10분마다 돌려도, 실행 1회 = 1일처럼 기록
    state_file: Path = Path("data/state.json")

    # 산출물 루트
    raw_dir: Path = Path("data/raw")
    curated_dir: Path = Path("data/curated")
    feature_dir: Path = Path("data/feature")
    fig_dir: Path = Path("fig")
    report_dir: Path = Path("report")
    logs_dir: Path = Path("logs")

    # 오프라인/장애 시 fallback (없으면 크롤링 실패 시 중단)
    fallback_csv: Path = Path("books_100.csv")  # 11~13회차에서 쓰던 파일이 있으면 재사용

CFG = Config()
