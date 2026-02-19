import subprocess, sys
from ch14_0_Config_common import CFG
from ch14_0_Utils_common import load_json, save_json, now_iso, log_error

def run(py, script):
    """(Runner) Part 2 운영 파이프라인을 1회 실행합니다(스케줄러용)."""
    subprocess.check_call([py, script])

def main():
    """(Runner) 실제 10분/1분 주기 운영을 가정한 '1회 실행' 엔트리포인트입니다."""
    py = sys.executable
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    try:
        run(py, "ch14_p1_1_Collector_save_raw_html.py")
        run(py, "ch14_p2_2_Cleaner_ops_add_sales_and_stock.py")
        run(py, "ch14_p2_3_Analyzer_ops_timeseries_topN_and_depletion.py")
        run(py, "ch14_p2_4_Reporter_ops_markdown_summary.py")
    except Exception as e:
        lp = log_error(CFG.logs_dir, "p2_ops_once", e)
        print("Ops once failed. log:", lp)
    finally:
        state["run_count"] = int(state.get("run_count", 0)) + 1
        state["last_run_at"] = now_iso()
        save_json(CFG.state_file, state)
        print("NEXT run_count =", state["run_count"])

if __name__ == "__main__":
    main()
