# ch14_1_collect.py
# Collector Agent: 원천(raw) 수집
#
# 목적(강의 관점):
# - "원본은 원본대로" 보존합니다(재현성/감사/디버깅).
# - 크롤링 결과는 HTML을 raw 폴더에 저장하고, 다음 단계에서 파싱/정제합니다.
#
# 출력:
# - data/raw/VYYYY-MM-DD/page-1.html ...
#
# 실행:
#   python ch14_1_collect.py

from pathlib import Path
import requests

from ch14_0_config import CFG
from ch14_0_utils import ensure_dir, load_state, get_virtual_date, now_iso, log_error

def collect_one(url: str) -> str:
    r = requests.get(url, timeout=15, headers={"User-Agent":"Mozilla/5.0"})
    r.raise_for_status()
    return r.text

def main() -> int:
    state = load_state(CFG.state_file)
    vdate = get_virtual_date(state)
    vtag = vdate.strftime("V%Y-%m-%d")
    out_dir = CFG.raw_dir / vtag
    ensure_dir(out_dir)

    try:
        for i in range(1, CFG.pages + 1):
            url = CFG.base_url.format(i)
            html = collect_one(url)
            (out_dir / f"page-{i}.html").write_text(html, encoding="utf-8")
            print(f"[{now_iso()}] saved raw:", out_dir / f"page-{i}.html")
        return 0
    except Exception as e:
        log_path = log_error(CFG.logs_dir, "collect", e)
        print("Collect failed. log:", log_path)

        # 실패 시: raw가 비어있으면 다음 단계가 동작 불가 -> 1 반환
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
