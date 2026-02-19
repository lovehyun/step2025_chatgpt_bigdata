from dataclasses import dataclass
from pathlib import Path

@dataclass
class Config:
    # Target site mapping
    url_pattern: str = "https://books.toscrape.com/catalogue/page-{}.html"
    max_pages: int = 50
    start_date: str = "2025-01-01"

    # State files
    state_file: Path = Path("data/state.json")
    inventory_file: Path = Path("data/inventory_state.json")

    # Output dirs
    raw_dir: Path = Path("data/raw")
    curated_dir: Path = Path("data/curated")
    feature_dir: Path = Path("data/feature")
    fig_dir: Path = Path("fig")
    report_dir: Path = Path("report")
    logs_dir: Path = Path("logs")

    # Offline fallback
    fallback_csv: Path = Path("books_100.csv")

CFG = Config()
