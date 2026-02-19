# 6_1_collect_urls_5pages.py (patched)
import pandas as pd, requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE = "https://books.toscrape.com/"
urls = []

for p in range(1, 6):  # 1~5페이지
    page_url = BASE if p == 1 else f"{BASE}catalogue/page-{p}.html"

    r = requests.get(page_url, timeout=10)
    r.raise_for_status()
    r.encoding = "utf-8"  # 인코딩 명시(안정성)

    soup = BeautifulSoup(r.text, "html.parser")

    for a in soup.select(".product_pod h3 a"):
        full = urljoin(page_url, a.get("href", ""))
        urls.append(full)

# 중복 제거 + 정렬(재현성)
dfu = pd.DataFrame({"detail_url": sorted(set(urls))})

dfu.to_csv("book_urls_100.csv", index=False, encoding="utf-8-sig")
print("detail urls:", len(dfu))
print(dfu.head(3).to_string(index=False))
