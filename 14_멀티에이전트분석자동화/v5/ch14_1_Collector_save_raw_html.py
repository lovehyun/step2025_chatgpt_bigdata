import requests
from ch14_0_Config_common import CFG
from ch14_0_Utils_common import (
    load_json, save_json, ensure_dir, now_iso, log_error,
    virtual_day_from_run, page_from_run
)

def main() -> int:
    """(Collector) 지정된 페이지 HTML을 다운로드하여 raw 폴더에 저장합니다."""
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")

    page_n = page_from_run(run_count, CFG.max_pages)
    url = CFG.url_pattern.format(page_n)

    out_dir = CFG.raw_dir / vtag
    ensure_dir(out_dir)
    out_html = out_dir / f"page-{page_n}.html"

    try:
        r = requests.get(url, timeout=15, headers={"User-Agent":"Mozilla/5.0"})
        r.raise_for_status()
        out_html.write_text(r.text, encoding="utf-8")
        print(f"[{now_iso()}] saved raw: {out_html}")

        state["last_run_at"] = now_iso()
        save_json(CFG.state_file, state)
        return 0
    except Exception as e:
        lp = log_error(CFG.logs_dir, "p1_collect", e)
        print("Collect failed. log:", lp)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
