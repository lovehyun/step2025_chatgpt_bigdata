"""ch14_0_Utils_common.py
공통 유틸 모음

- 날짜/가상일 계산
- JSON 로드/세이브
- 폴더 생성
- 로그 파일 누적 기록
- fig 저장: 최신(덮어쓰기) + 누적(VYYYY-MM-DD 하위폴더) 동시 저장
"""

from __future__ import annotations

import json
import os
import traceback
from pathlib import Path
from datetime import datetime, date, timedelta
from typing import Any, Dict, Optional, Union


# -------------------------
# Basic helpers
# -------------------------
def ensure_dir(path: Union[str, Path]) -> None:
    p = Path(path)
    # 파일 경로가 들어올 수도 있으니, 디렉토리면 그대로 / 파일이면 parent 생성
    target = p if p.suffix == "" else p.parent
    target.mkdir(parents=True, exist_ok=True)


def now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def load_json(path: Union[str, Path], default: Any) -> Any:
    p = Path(path)
    if not p.exists():
        return default
    try:
        with p.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path: Union[str, Path], obj: Any) -> None:
    p = Path(path)
    ensure_dir(p.parent)
    with p.open("w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


# -------------------------
# Virtual day / page helpers
# -------------------------
def _parse_start_date(start_date: Union[str, date, datetime]) -> date:
    """CFG.start_date가 str(YYYY-MM-DD)여도 동작하도록 안전하게 date로 변환"""
    if isinstance(start_date, datetime):
        return start_date.date()
    if isinstance(start_date, date):
        return start_date
    if isinstance(start_date, str):
        s = start_date.strip()
        # ISO(YYYY-MM-DD) 우선
        try:
            return datetime.fromisoformat(s).date()
        except Exception:
            pass
        # 혹시 'YYYY/MM/DD' 같은 변형
        for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d"):
            try:
                return datetime.strptime(s, fmt).date()
            except Exception:
                continue
    # 최후 fallback: 오늘
    return datetime.now().date()


def virtual_day_from_run(start_date: Union[str, date, datetime], run_count: int) -> date:
    start = _parse_start_date(start_date)
    return start + timedelta(days=int(run_count))


def page_from_run(run_count: int, max_pages: int) -> int:
    """
    run_count를 기준으로 수집 페이지 번호를 결정합니다.
    max_pages 범위 안에서 순환합니다.
    """
    if max_pages <= 0:
        return 1
    return (int(run_count) % int(max_pages)) + 1


# -------------------------
# Logging (append)
# -------------------------
def log_event(log_file: Union[str, Path], level: str, step: str, msg: str, data: Optional[Dict[str, Any]] = None) -> None:
    """로그를 파일에 누적 기록하고(기본), 콘솔에도 출력합니다.

    - 강의/디버깅 편의를 위해 콘솔 출력이 기본 ON 입니다.
    - 끄고 싶으면 환경변수 LOG_TO_CONSOLE=0 을 설정하세요.
    """
    p = Path(log_file)
    ensure_dir(p.parent)
    payload = data or {}
    line = f"[{now_iso()}] {level:<5} step={step} msg={msg} | {json.dumps(payload, ensure_ascii=False)}"

    # 1) 파일 누적
    with p.open("a", encoding="utf-8") as f:
        f.write(line + "\n")

    # 2) 콘솔 출력(기본 ON)
    if os.getenv("LOG_TO_CONSOLE", "1") != "0":
        print(line)


def log_exception(log_file: Union[str, Path], step: str, exc: Exception) -> None:
    p = Path(log_file)
    ensure_dir(p.parent)
    tb = traceback.format_exc()
    line = f"[{now_iso()}] ERROR step={step} msg={repr(exc)}\n{tb}\n"
    with p.open("a", encoding="utf-8") as f:
        f.write(line)


# -------------------------
# Figure saving (dual outputs)
# -------------------------
def save_fig_dual(vfig_dir: Union[str, Path], vtag: str, latest_name: str, vname: str) -> None:
    """현재 fig(덮어쓰기) + 누적 fig(VYYYY-MM-DD 폴더) 동시 저장

    - vfig_dir: 보통 CFG.fig_dir / vtag
    - latest_name: fig/ 아래에 저장할 파일명 (예: 'daily_total_sold.png')
    - vname: 누적 폴더에 저장할 파일명 (예: 'daily_total_sold.png')
    """
    import matplotlib.pyplot as plt  # matplotlib이 없는 환경이면 여기서 터지며, 호출부에서 제어 가능

    vdir = Path(vfig_dir)
    ensure_dir(vdir)

    # 누적 저장: fig/VYYYY-MM-DD/<vname>
    out_v = vdir / vname

    # 최신 저장: fig/<latest_name>
    # vfig_dir가 fig/VYYYY-MM-DD 이므로 parent가 fig
    out_latest = vdir.parent / latest_name

    plt.savefig(out_v, dpi=150, bbox_inches="tight")
    plt.savefig(out_latest, dpi=150, bbox_inches="tight")
