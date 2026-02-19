import argparse
import os
import subprocess
import sys
from datetime import datetime

def main():
    """(목적) Part 1(수집→정제→분석→리포트)을 '하루치' 1회 실행합니다."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["local", "real"], default=os.getenv("PIPELINE_MODE", "local"),
                    help="local=로컬 CSV 기반 / real=실제 URL 수집")
    args = ap.parse_args()

    # 모드 통일(하위 스크립트 공통 사용)
    os.environ["PIPELINE_MODE"] = args.mode

    from agents.common.ch14_0_Config_common import CFG
    from agents.common.ch14_0_Utils_common import load_json, save_json, now_iso, ensure_dir, log_event, log_exception

    # 이번 실행의 시작 시각 기준으로 1개 로그 파일을 쓰고, 이후 계속 누적합니다.
    # - 데몬(반복 실행)이 이미 RUN_LOG_FILE을 지정해 준 경우: 그 파일을 그대로 사용
    # - 단독 실행인 경우: 지금 시각 기준으로 새 로그 파일 생성
    ensure_dir(CFG.logs_dir)
    if not os.getenv("RUN_LOG_FILE"):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        prefix = "LOCAL" if args.mode == "local" else "REAL"
        run_log_file = CFG.logs_dir / f"run_{prefix}_{ts}.txt"
        os.environ["RUN_LOG_FILE"] = str(run_log_file)
    py = sys.executable

    # run_count는 '가상일'을 결정하는 핵심 상태입니다.
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state.get("run_count", 0))

    log_event(CFG.main_log_file, "INFO", "runner_p1", "RUN START",
              {"run_count": run_count, "mode": args.mode, "py": py})

    steps = [
        ("collector", "ch14_1_Collector_collect_raw_page_chunk"),
        ("cleaner", "ch14_2_Cleaner_make_curated_basic"),
        ("analyzer", "ch14_3_Analyzer_basic_kpi_and_charts"),
        ("reporter", "ch14_4_Reporter_daily_basic"),
    ]

    total = len(steps)
    for idx, (step, script) in enumerate(steps, start=1):
        try:
            log_event(CFG.main_log_file, "INFO", step, f"STEP {idx}/{total} START", {"script": script})
            subprocess.check_call([py, '-m', f'agents.{script}'])
            log_event(CFG.main_log_file, "INFO", step, f"STEP {idx}/{total} DONE", {"script": script})
        except Exception as e:
            log_exception(CFG.main_log_file, step, e)
            raise

    # 다음 가상일로 넘어가도록 run_count 증가
    state["run_count"] = run_count + 1
    state["last_run_at"] = now_iso()
    save_json(CFG.state_file, state)

    log_event(CFG.main_log_file, "INFO", "runner_p1", "RUN DONE",
              {"next_run_count": state["run_count"], "last_run_at": state["last_run_at"]})

if __name__ == "__main__":
    main()
