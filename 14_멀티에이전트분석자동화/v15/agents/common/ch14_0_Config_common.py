import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]   # agents/common/.. -> project root
load_dotenv(PROJECT_ROOT / ".env")                   # 루트의 .env를 항상 로드

@dataclass(frozen=True)
class Config:
    # ===== 실행 모드(하나로 통일) =====
    # - local: 로컬 CSV(books_100.csv) 기반 실습/테스트
    # - real : 실제 URL 수집(운영/확장)
    mode: str = os.getenv("PIPELINE_MODE", "local").lower()

    # ===== 가상 운영 설정 =====
    start_date: str = os.getenv("VIRTUAL_START_DATE", "2025-01-01")
    max_pages: int = int(os.getenv("MAX_PAGES", "50"))
    url_pattern: str = os.getenv("BOOKS_URL_PATTERN", "https://books.toscrape.com/catalogue/page-{}.html")

    # ===== local 모드 입력(=fallback) =====
    fallback_csv: Path = Path(os.getenv("FALLBACK_CSV", "books_100.csv"))
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "20"))
    wrap_csv: bool = os.getenv("WRAP_CSV", "1") not in ("0", "false", "False")

    # ===== 출력 디렉토리 =====
    raw_dir: Path = Path("data/raw")
    curated_dir: Path = Path("data/curated")
    feature_dir: Path = Path("data/feature")
    fig_dir: Path = Path("fig")
    report_dir: Path = Path("report")
    logs_dir: Path = Path("logs")

    # ===== 상태 파일 =====
    state_file: Path = Path("state/run_state.json")
    inventory_state_file: Path = Path("state/inventory_state.json")

    # ===== 로그 파일 =====
    # - runner/daemon이 시작 시각 기준으로 1개를 만들고, RUN_LOG_FILE로 하위 단계에 공유합니다.
    # - 개별 스크립트를 단독 실행하면(학습/테스트), 아래 기본 규칙으로 생성됩니다.
    @property
    def main_log_file(self) -> Path:
        p = os.getenv("RUN_LOG_FILE")
        if p:
            return Path(p)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        prefix = "LOCAL" if self.mode == "local" else "REAL"
        return self.logs_dir / f"run_{prefix}_{ts}.txt"

CFG = Config()
