import json
import traceback
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Dict, Any

def now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def ensure_dir(p: Path) -> None:
    p.mkdir(parents=True, exist_ok=True)

def log_error(logs_dir: Path, step: str, e: Exception) -> str:
    ensure_dir(logs_dir)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = logs_dir / f"error_{step}_{ts}.log"
    out.write_text(
        f"[{now_iso()}] step={step}\n{repr(e)}\n\n{traceback.format_exc()}",
        encoding="utf-8",
    )
    return str(out)

def load_json(p: Path, default: Dict[str, Any]) -> Dict[str, Any]:
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return default

def save_json(p: Path, obj: Dict[str, Any]) -> None:
    ensure_dir(p.parent)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

def parse_date(s: str) -> date:
    y, m, d = s.split("-")
    return date(int(y), int(m), int(d))

def virtual_day_from_run(start_date: str, run_count: int) -> date:
    return parse_date(start_date) + timedelta(days=run_count)

def page_from_run(run_count: int, max_pages: int) -> int:
    return 1 + (run_count % max_pages)
