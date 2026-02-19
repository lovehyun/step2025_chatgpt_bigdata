import argparse
import os
import subprocess
import sys
import time
from datetime import datetime

def main():
    """(목적) Part 1을 interval(초) 간격으로 반복 실행하여 '매일 배치'를 흉내냅니다."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["local","real"], default=os.getenv("PIPELINE_MODE","local"))
    ap.add_argument("--interval", type=int, default=10, help="루프 간격(초)")
    ap.add_argument("--runs", type=int, default=5, help="총 실행 횟수")
    args = ap.parse_args()

    os.environ["PIPELINE_MODE"] = args.mode

    # 데몬 시작 시각 기준: 하나의 로그 파일에 계속 누적
    from agents.common.ch14_0_Config_common import CFG
    from agents.common.ch14_0_Utils_common import ensure_dir, log_event, log_exception

    ensure_dir(CFG.logs_dir)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = "LOCAL" if args.mode == "local" else "REAL"
    log_file = CFG.logs_dir / f"run_{prefix}_{ts}.txt"
    os.environ["RUN_LOG_FILE"] = str(log_file)

    py = sys.executable
    runner = "ch14_5_Runner_once_basic"

    log_event(CFG.main_log_file, "INFO", "daemon_p1", "DAEMON START",
              {"mode": args.mode, "interval": args.interval, "runs": args.runs, "runner": runner})

    for i in range(args.runs):
        try:
            log_event(CFG.main_log_file, "INFO", "daemon_p1", "TICK START", {"tick": i})
            subprocess.check_call([py, '-m', f'agents.{runner}', '--mode', args.mode])
            log_event(CFG.main_log_file, "INFO", "daemon_p1", "TICK DONE", {"tick": i})
        except Exception as e:
            log_exception(CFG.main_log_file, "daemon_p1", e)
        if i != args.runs - 1:
            time.sleep(args.interval)

    log_event(CFG.main_log_file, "INFO", "daemon_p1", "DAEMON DONE", {"runs": args.runs})

if __name__ == "__main__":
    main()
