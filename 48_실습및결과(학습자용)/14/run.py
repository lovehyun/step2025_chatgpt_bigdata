"""
run.py (강의용 실행 진입점)

- --pipeline basic    : Part 1(기초) 데몬 실행 -> agents/ch14_6_...
- --pipeline extended : Part 2(확장/운영) 데몬 실행 -> agents/ch14_16_...

주의:
- 본 프로젝트는 상대 경로(data/, logs/, report/, fig/, state/)를 사용합니다.
- 따라서 프로젝트 루트에서 실행하는 것을 전제로 합니다.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

# .env 로드(OPENAI_API_KEY 등)
load_dotenv()


def ensure_project_root() -> None:
    # run.py가 있는 폴더를 프로젝트 루트로 가정하고, cwd를 강제로 맞춥니다.
    root = Path(__file__).resolve().parent
    os.chdir(root)


def main() -> int:
    ensure_project_root()

    ap = argparse.ArgumentParser()
    ap.add_argument("--pipeline", choices=["basic", "extended"], default="basic",
                    help="basic=Part1(기초), extended=Part2(확장/운영)")
    ap.add_argument("--mode", choices=["local", "real"], default=os.getenv("PIPELINE_MODE", "local"),
                    help="local=로컬 CSV 기반 / real=실제 URL 수집")
    ap.add_argument("--interval", type=int, default=int(os.getenv("PIPELINE_INTERVAL", "10")),
                    help="데몬 루프 간격(초)")
    ap.add_argument("--runs", type=int, default=int(os.getenv("PIPELINE_RUNS", "5")),
                    help="총 실행 횟수(강의용으로 제한)")
    args = ap.parse_args()

    # 하위 스크립트들이 공통으로 참조하는 환경변수
    os.environ["PIPELINE_MODE"] = args.mode

    if args.pipeline == "basic":
        daemon_mod = "agents.ch14_6_Daemon_run_interval_like_cron"
    else:
        daemon_mod = "agents.ch14_16_Daemon_run_ops_interval_like_cron"

    py = sys.executable
    cmd = [py, "-m", daemon_mod, "--mode", args.mode, "--interval", str(args.interval), "--runs", str(args.runs)]

    print(f"[run.py] pipeline={args.pipeline} mode={args.mode} interval={args.interval}s runs={args.runs}")
    print(f"[run.py] exec: {' '.join(cmd)}")

    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
