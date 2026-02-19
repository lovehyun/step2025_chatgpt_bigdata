import pandas as pd

from agents.common.ch14_0_Config_common import CFG
from agents.common.ch14_0_Utils_common import (
    load_json, ensure_dir, now_iso,
    virtual_day_from_run, page_from_run, log_event, log_exception
)

def main() -> int:
    """(Cleaner/Part1) raw(page-N.csv)을 최소 표준화해 curated/books.csv로 저장합니다."""
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")
    page_n = page_from_run(run_count, CFG.max_pages)

    raw_csv = CFG.raw_dir / vtag / f"page-{page_n}.csv"
    out_dir = CFG.curated_dir / vtag
    ensure_dir(out_dir)
    out_csv = out_dir / "books.csv"

    step="cleaner_p1"
    log_event(CFG.main_log_file, "INFO", step, "start", {"input": str(raw_csv)})
    try:
        if not raw_csv.exists():
            log_event(CFG.main_log_file, "WARN", step, "input missing - skip", {"input": str(raw_csv)})
            return 0

        df = pd.read_csv(raw_csv)
        df["price_gbp"] = pd.to_numeric(df.get("price_gbp"), errors="coerce")
        df["rating"] = pd.to_numeric(df.get("rating"), errors="coerce")

        df = df[["date","page","rank","title","price_gbp","rating","product_url"]]
        df.to_csv(out_csv, index=False, encoding="utf-8-sig")
        log_event(CFG.main_log_file, "INFO", step, "success", {"saved": str(out_csv), "rows": len(df)})
        print(f"[{now_iso()}] saved curated(Part1): {out_csv} rows={len(df)}")
        return 0
    except Exception as e:
        log_exception(CFG.main_log_file, step, e)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
