import re
import hashlib
import pandas as pd
import requests
from bs4 import BeautifulSoup

from agents.common.ch14_0_Config_common import CFG
from agents.common.ch14_0_Utils_common import (
    load_json, save_json, ensure_dir, now_iso,
    virtual_day_from_run, page_from_run, log_event, log_exception
)

RATING_MAP = {"One":1,"Two":2,"Three":3,"Four":4,"Five":5}

def _parse_online_page(html: str) -> pd.DataFrame:
    """(목적) 온라인 HTML 페이지에서 도서 목록을 파싱해 DataFrame으로 변환합니다."""
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("article.product_pod")
    rows = []
    for idx, c in enumerate(cards, start=1):
        a = c.select_one("h3 a")
        title = a.get("title", "") if a else ""
        href = a.get("href", "") if a else ""
        product_url = ("https://books.toscrape.com/catalogue/" + href.replace("../../../", "")) if href else ""

        price_txt = (c.select_one(".price_color") or {}).get_text(strip=True)
        price_num = re.sub(r"[^\d\.]", "", price_txt)
        price_gbp = float(price_num) if price_num else None

        rating_cls = (c.select_one("p.star-rating") or {}).get("class", [])
        rating_word = next((x for x in rating_cls if x in RATING_MAP), None)
        rating = RATING_MAP.get(rating_word) if rating_word else None

        rows.append({"rank": idx, "title": title, "price_gbp": price_gbp, "rating": rating, "product_url": product_url})
    return pd.DataFrame(rows)

def _stable_id(s: str) -> str:
    """(목적) 프로세스가 달라도 동일한 URL 키를 만들기 위한 안정 해시를 생성합니다."""
    return hashlib.md5(s.encode("utf-8")).hexdigest()[:12]

def _slice_fallback_chunk(run_count: int) -> pd.DataFrame:
    """(목적) fallback CSV를 chunk_size만큼 잘라 '페이지'처럼 반환합니다(끝나면 반복 가능)."""
    if not CFG.fallback_csv.exists():
        raise FileNotFoundError(f"fallback_csv not found: {CFG.fallback_csv}")

    df = pd.read_csv(CFG.fallback_csv)

    if "title" not in df.columns:
        df["title"] = df.get("name", "")

    if "price_gbp" not in df.columns:
        df["price_gbp"] = pd.to_numeric(df.get("price_gbp", df.get("price", None)), errors="coerce")

    if "rating" not in df.columns:
        df["rating"] = pd.to_numeric(df.get("rating"), errors="coerce")

    df = df[["title", "price_gbp", "rating"]].copy()
    df["title"] = df["title"].astype(str).str.strip()
    df.loc[df["title"] == "", "title"] = "Unknown Title"

    # hash() 대신 안정 해시(md5)를 사용해야 daemon(subprocess)에서도 URL이 변하지 않습니다.
    df["product_url"] = df["title"].apply(lambda t: f"https://example.local/{_stable_id(t)}")

    n = len(df)
    if n == 0:
        return df

    start = run_count * CFG.chunk_size
    if CFG.wrap_csv:
        start = start % n
    end = start + CFG.chunk_size

    if end <= n:
        chunk = df.iloc[start:end].copy()
    else:
        part1 = df.iloc[start:n].copy()
        part2 = df.iloc[0:max(0, end - n)].copy() if CFG.wrap_csv else df.iloc[0:0].copy()
        chunk = pd.concat([part1, part2], ignore_index=True)

    chunk.insert(0, "rank", range(1, len(chunk) + 1))
    return chunk

def main() -> int:
    """(Collector) raw 단계 산출물(page-N.csv)을 저장합니다."""
    state = load_json(CFG.state_file, {"run_count": 0, "last_run_at": None})
    run_count = int(state["run_count"])
    vdate = virtual_day_from_run(CFG.start_date, run_count)
    vtag = vdate.strftime("V%Y-%m-%d")

    page_n = page_from_run(run_count, CFG.max_pages)
    out_dir = CFG.raw_dir / vtag
    ensure_dir(out_dir)
    out_csv = out_dir / f"page-{page_n}.csv"

    step="collector"
    log_event(CFG.main_log_file, "INFO", step, "start", {"run_count": run_count, "vtag": vtag, "page": page_n, "mode": CFG.mode})
    try:
        if CFG.mode == "real":
            url = CFG.url_pattern.format(page_n)
            r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
            df = _parse_online_page(r.text)
        else:
            df = _slice_fallback_chunk(run_count)

        df.insert(0, "date", vdate.isoformat())
        df.insert(1, "page", page_n)

        df.to_csv(out_csv, index=False, encoding="utf-8-sig")
        state["last_run_at"] = now_iso()
        save_json(CFG.state_file, state)
        log_event(CFG.main_log_file, "INFO", step, "success", {"saved": str(out_csv), "rows": len(df)})
        print(f"[{now_iso()}] saved raw: {out_csv} rows={len(df)} mode={CFG.mode}")
        return 0
    except Exception as e:
        log_exception(CFG.main_log_file, step, e)
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
