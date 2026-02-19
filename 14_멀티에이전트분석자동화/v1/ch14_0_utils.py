# ch14_0_utils.py
# 14회차: 공용 유틸(로그, state, 폴더 생성)
import json
import traceback
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Dict, Any

def now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def ensure_dir(p: Path) -> None:
    p.mkdir(parents=True, exist_ok=True)

def load_state(state_file: Path) -> Dict[str, Any]:
    if state_file.exists():
        return json.loads(state_file.read_text(encoding="utf-8"))
    return {"virtual_day": 0, "last_run_at": None}

def save_state(state_file: Path, state: Dict[str, Any]) -> None:
    ensure_dir(state_file.parent)
    state_file.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")

def get_virtual_date(state: Dict[str, Any], start: date = date(2025, 1, 1)) -> date:
    # 실행 1회마다 하루 증가(virtual_day)
    return start + timedelta(days=int(state.get("virtual_day", 0)))

def log_error(logs_dir: Path, step: str, e: Exception) -> str:
    ensure_dir(logs_dir)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = logs_dir / f"error_{step}_{ts}.log"
    out.write_text(
        f"[{now_iso()}] step={step}\n{repr(e)}\n\n{traceback.format_exc()}",
        encoding="utf-8",
    )
    return str(out)
