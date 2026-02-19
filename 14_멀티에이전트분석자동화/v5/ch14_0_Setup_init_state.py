from ch14_0_Config_common import CFG
from ch14_0_Utils_common import ensure_dir, save_json, now_iso

def main():
    """실습 시작 전 폴더/상태 파일을 초기화합니다(최초 1회 실행 권장)."""
    for p in [CFG.raw_dir, CFG.curated_dir, CFG.feature_dir, CFG.fig_dir, CFG.report_dir, CFG.logs_dir]:
        ensure_dir(p)

    if not CFG.state_file.exists():
        save_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
        print("OK init:", CFG.state_file)

    if not CFG.inventory_file.exists():
        save_json(CFG.inventory_file, {"products": {}})
        print("OK init:", CFG.inventory_file)

    print("READY at", now_iso())

if __name__ == "__main__":
    main()
