import subprocess, sys
from ch14_0_Config_common import CFG
from ch14_0_Utils_common import load_json, save_json, now_iso, log_error

def run(py, script):
    """(Runner) 하위 스크립트를 순서대로 실행합니다(각 단계는 파일 계약을 따른다고 가정)."""
    subprocess.check_call([py, script])

def main(days: int = 30):
    """(Runner) 루프를 통해 가상 30일치(=30회 실행) 데이터를 빠르게 생성합니다."""
    py = sys.executable
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})

    for i in range(days):
        try:
            print(f"\n[{now_iso()}] === SIM DAY ({i+1}/{days}) run_count={state['run_count']} ===")
            run(py, "ch14_p1_1_Collector_save_raw_html.py")
            run(py, "ch14_p2_2_Cleaner_ops_add_sales_and_stock.py")
            run(py, "ch14_p2_3_Analyzer_ops_timeseries_topN_and_depletion.py")
            run(py, "ch14_p2_4_Reporter_ops_markdown_summary.py")
        except Exception as e:
            lp = log_error(CFG.logs_dir, "p2_sim_loop", e)
            print("Sim loop failed. log:", lp)
        finally:
            state["run_count"] = int(state.get("run_count", 0)) + 1
            state["last_run_at"] = now_iso()
            save_json(CFG.state_file, state)

    print("\nDONE. virtual days generated:", days)
    print("Key chart:", (CFG.fig_dir / "stock_depletion_top3.png").as_posix())

if __name__ == "__main__":
    main()
