# ch14_5_run_all.py
# Orchestrator: 멀티 에이전트 파이프라인 실행(난이도 낮게)
#
# 목적(강의 관점):
# - 각 파일은 "한 가지 역할"만 담당합니다.
# - 이 파일은 순서대로 실행하고, 마지막에 state(virtual_day)를 증가시킵니다.
#
# 실행:
#   python ch14_5_run_all.py

import subprocess
import sys

from ch14_0_config import CFG
from ch14_0_utils import load_state, save_state, now_iso, log_error

def run(py, script):
    print(f"[{now_iso()}] >", script)
    subprocess.check_call([py, script])

def main():
    py = sys.executable
    state = load_state(CFG.state_file)

    try:
        # 1) raw 수집
        run(py, "ch14_1_collect.py")
        # 2) 정제 CSV
        run(py, "ch14_2_clean.py")
        # 3) 분석 + 차트
        run(py, "ch14_3_analyze.py")
        # 4) 리포트
        run(py, "ch14_4_report.py")

        # 성공 시에만 virtual_day 증가
        state["virtual_day"] = int(state.get("virtual_day", 0)) + 1
        state["last_run_at"] = now_iso()
        save_state(CFG.state_file, state)

        print("DONE. virtual_day =", state["virtual_day"])
        return 0
    except Exception as e:
        log_path = log_error(CFG.logs_dir, "run_all", e)
        print("Pipeline failed. log:", log_path)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
