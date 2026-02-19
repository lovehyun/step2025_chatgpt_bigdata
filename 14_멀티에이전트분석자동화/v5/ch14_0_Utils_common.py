import json
import traceback
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Dict, Any

def now_iso() -> str:
    """현재 시간을 사람이 읽기 쉬운 문자열(YYYY-MM-DD HH:MM:SS)로 반환합니다."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def ensure_dir(p: Path) -> None:
    """폴더가 없으면 생성합니다(중간 경로 포함)."""
    p.mkdir(parents=True, exist_ok=True)

def log_error(logs_dir: Path, step: str, e: Exception) -> str:
    """예외 발생 시 스택트레이스를 파일로 남기고, 로그 파일 경로를 반환합니다."""
    ensure_dir(logs_dir)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = logs_dir / f"error_{step}_{ts}.log"
    out.write_text(
        f"[{now_iso()}] step={step}\n{repr(e)}\n\n{traceback.format_exc()}",
        encoding="utf-8",
    )
    return str(out)

def load_json(p: Path, default: Dict[str, Any]) -> Dict[str, Any]:
    """JSON 파일이 있으면 로드하고, 없으면 default를 반환합니다."""
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return default

def save_json(p: Path, obj: Dict[str, Any]) -> None:
    """딕셔너리를 JSON 파일로 저장합니다(한글 깨짐 방지: ensure_ascii=False)."""
    ensure_dir(p.parent)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

def parse_date(s: str) -> date:
    """YYYY-MM-DD 문자열을 date 객체로 변환합니다."""
    y, m, d = s.split("-")
    return date(int(y), int(m), int(d))

def virtual_day_from_run(start_date: str, run_count: int) -> date:
    """run_count를 기준으로 가상일(START_DATE + run_count일)을 계산합니다."""
    return parse_date(start_date) + timedelta(days=run_count)

def page_from_run(run_count: int, max_pages: int) -> int:
    """run_count를 기준으로 수집 페이지 번호(1~max_pages)를 순환 계산합니다."""
    return 1 + (run_count % max_pages)
