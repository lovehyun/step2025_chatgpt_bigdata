from dataclasses import dataclass
from pathlib import Path
from typing import List

@dataclass
class Config:
    # (공통) 타겟 사이트 설정
    url_pattern: str = "https://books.toscrape.com/catalogue/page-{}.html"
    max_pages: int = 50
    start_date: str = "2025-01-01"

    # (옵션) 재고 소진 곡선을 “특정 도서 1~3권”으로 고정하고 싶을 때 사용
    # - 제목에 포함되는 키워드를 1~3개 넣으세요(부분 문자열 매칭)
    # - 비워두면 Top Seller 상위 3개를 자동 선택합니다.
    fixed_depletion_title_keywords: List[str] = None  # 예: ["Travel", "Mystery", "Poems"]

    # (공통) 상태 저장 파일
    state_file: Path = Path("data/state.json")
    inventory_file: Path = Path("data/inventory_state.json")

    # (공통) 출력 디렉토리
    raw_dir: Path = Path("data/raw")
    curated_dir: Path = Path("data/curated")
    feature_dir: Path = Path("data/feature")
    fig_dir: Path = Path("fig")
    report_dir: Path = Path("report")
    logs_dir: Path = Path("logs")

    # (오프라인) 네트워크 실패 시 대체 CSV
    fallback_csv: Path = Path("books_100.csv")

CFG = Config()
