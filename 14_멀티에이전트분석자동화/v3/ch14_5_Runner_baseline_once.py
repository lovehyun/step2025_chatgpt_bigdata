import subprocess, sys
from ch14_0_Config_common import CFG
from ch14_0_Utils_common import load_json, save_json, now_iso, log_error

def run(py, script):
    subprocess.check_call([py, script])

def main():
    py = sys.executable
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    try:
        run(py, "ch14_1_Collector_save_raw_html.py")
        run(py, "ch14_2_Cleaner_parse_to_curated_csv.py")
        run(py, "ch14_3_Analyzer_daily_kpi_and_basic_charts.py")
        run(py, "ch14_4_Reporter_write_daily_markdown.py")
    except Exception as e:
        lp = log_error(CFG.logs_dir, "baseline_run", e)
        print("Baseline run failed. log:", lp)
    finally:
        state["run_count"] = int(state.get("run_count", 0)) + 1
        state["last_run_at"] = now_iso()
        save_json(CFG.state_file, state)
        print("NEXT run_count =", state["run_count"])

if __name__ == "__main__":
    main()
