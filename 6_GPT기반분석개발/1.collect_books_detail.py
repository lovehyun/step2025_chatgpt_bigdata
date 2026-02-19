# 6_1_collect_urls_5pages.py
import pandas as pd, requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE = "https://books.toscrape.com/"
urls = []

for p in range(1, 6):  # 1~5페이지
    page_url = BASE if p == 1 else f"{BASE}catalogue/page-{p}.html"
    soup = BeautifulSoup(requests.get(page_url).text, "html.parser")
    urls += [urljoin(page_url, a["href"]) for a in soup.select(".product_pod h3 a")]

dfu = pd.DataFrame({"detail_url": pd.Series(urls).drop_duplicates()})
dfu.to_csv("book_urls_100.csv", index=False)
print("detail urls:", len(dfu))
