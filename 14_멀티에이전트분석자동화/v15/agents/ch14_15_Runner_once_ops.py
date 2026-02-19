# ch14_15_Runner_once_ops.py
# Part2(OPS) 러너: 1회 실행(collector -> cleaner(p1) -> cleaner(p2) -> analyzer(p2) -> reporter(daily) -> reporter(weekly))
# - 강의용: 콘솔에는 STEP 진행상태만, 상세는 logs/run_*.txt에 누적
# - 중요한 규칙:
#   1) 스크립트 실행 인자 분리(subprocess에 "file.py --arg" 형태로 넣지 않음)
#   2) 정상 완료 시 run_count를 +1 하여 다음 가상일로 전진

from __future__ import annotations

import argparse
import subprocess
import sys

from agents.common.ch14_0_Config_common import CFG
from agents.common.ch14_0_Utils_common import load_json, save_json, now_iso, log_event, log_exception


def run_step(py: str, step: str, script: str, args: list[str], idx: int, total: int) -> None:
    shown = f"{script} {' '.join(args)}".rstrip()
    print(f"[{now_iso()}] STEP {idx}/{total} START: {shown}")
    log_event(CFG.main_log_file, "INFO", step, f"STEP {idx}/{total} START", {"script": script, "args": args})

    # NOTE: subprocess 오류가 나면 stderr/stdout을 그대로 콘솔+로그에 보여줘야 원인 추적이 가능합니다.
    try:
        proc = subprocess.run([py, '-m', f'agents.{script}', *args], text=True, capture_output=True)
        if proc.returncode != 0:
            # stderr/stdout을 그대로 노출 (강의/디버깅용)
            if proc.stdout:
                print(proc.stdout.rstrip())
            if proc.stderr:
                print(proc.stderr.rstrip())
            err = subprocess.CalledProcessError(proc.returncode, [py, '-m', f'agents.{script}', *args])
            raise err

        if proc.stdout:
            # 각 스텝이 print를 찍는 경우 그대로 보여줌
            print(proc.stdout.rstrip())

        print(f"[{now_iso()}] STEP {idx}/{total} DONE : {script}")
        log_event(CFG.main_log_file, "INFO", step, f"STEP {idx}/{total} DONE", {"script": script})

    except Exception as e:
        print(f"[{now_iso()}] STEP {idx}/{total} ERROR: {shown} -> {e}")
        log_exception(CFG.main_log_file, step, e)
        raise


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["local", "real"], default="local", help="local=books_100.csv 기반, real=실제 수집")
    ap.add_argument("--no-plots", action="store_true", help="그래프 생성 생략(기본: 생성)")
    args = ap.parse_args()

    py = sys.executable

    # (step, script, extra_args)
    steps: list[tuple[str, str, list[str]]] = [
        ("collector",   "ch14_1_Collector_collect_raw_page_chunk", ["--mode", args.mode]),
        ("cleaner_p1",  "ch14_2_Cleaner_make_curated_basic",      []),
        ("cleaner_p2",  "ch14_12_Cleaner_make_curated_with_sales_stock", []),
        ("analyzer_p2", "ch14_13_Analyzer_timeseries_topN_and_depletion_graphs",
                        (["--no-plots"] if args.no_plots else [])),
        ("report_p2_daily",  "ch14_14a_Reporter_daily_ops", []),
        ("report_p2_weekly", "ch14_14b_Reporter_weekly_llm_insights", []),
    ]

    total = len(steps)
    for idx, (step, script, sargs) in enumerate(steps, start=1):
        run_step(py, step, script, sargs, idx, total)

    # 정상 완료 시 run_count 증가 (다음 tick에서 V+1로 진행)
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    state["run_count"] = int(state.get("run_count", 0)) + 1
    state["last_run_at"] = now_iso()
    save_json(CFG.state_file, state)

    log_event(CFG.main_log_file, "INFO", "runner_ops", "success", {"run_count": state["run_count"]})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
