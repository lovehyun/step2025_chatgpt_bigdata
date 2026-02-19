from agents.common.ch14_0_Config_common import CFG
from agents.common.ch14_0_Utils_common import ensure_dir, save_json, now_iso, log_event

def main():
    """실습 시작 전 폴더/상태 파일을 초기화합니다(최초 1회 실행)."""
    for p in [CFG.raw_dir, CFG.curated_dir, CFG.feature_dir, CFG.fig_dir, CFG.report_dir, CFG.logs_dir]:
        ensure_dir(p)

    if not CFG.state_file.exists():
        save_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
        log_event(CFG.main_log_file, "INFO", "setup", "init state.json created")

    if not CFG.inventory_state_file.exists():
        save_json(CFG.inventory_state_file, {"products": {}})
        log_event(CFG.main_log_file, "INFO", "setup", "init inventory_state.json created")

    log_event(CFG.main_log_file, "INFO", "setup", f"READY at {now_iso()}")
    print("READY at", now_iso())

if __name__ == "__main__":
    main()
