# 6_1_collect_urls_5pages.py (patched + page log)
import pandas as pd, requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE = "https://books.toscrape.com/"
urls = []

for p in range(1, 6):  # 1~5페이지 (페이지당 20개의 books, 총 100개)
# for p in range(1, 21):  # 1~20페이지 (페이지당 20개의 books, 총 400개)
    page_url = BASE if p == 1 else f"{BASE}catalogue/page-{p}.html"

    r = requests.get(page_url, timeout=10)
    r.raise_for_status()
    r.encoding = "utf-8"

    soup = BeautifulSoup(r.text, "html.parser")

    page_urls = []  # ✅ 페이지별 임시 저장
    for a in soup.select(".product_pod h3 a"):
        full = urljoin(page_url, a.get("href", ""))
        page_urls.append(full)

    urls.extend(page_urls)

    # ✅ 페이지 단위 로그 출력
    print(f"[page {p}] collected: {len(page_urls)} (total: {len(urls)})")

# 중복 제거 + 정렬(재현성)
dfu = pd.DataFrame({"detail_url": sorted(set(urls))})
dfu.to_csv("book_urls_100.csv", index=False, encoding="utf-8-sig")
# dfu.to_csv("book_urls_400.csv", index=False, encoding="utf-8-sig")

print("final unique urls:", len(dfu))
print(dfu.head(3).to_string(index=False))
