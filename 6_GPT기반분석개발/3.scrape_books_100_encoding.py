# 6_2_scrape_books_100.py (patched)
# - Â£ 인코딩 이슈 방지: 가격에서 숫자만 추출
# - 요청 안정성: timeout, raise_for_status, encoding 명시

import re, pandas as pd, requests
from bs4 import BeautifulSoup

urls = pd.read_csv("book_urls_100.csv")["detail_url"].tolist()
rate_map = {"One":1,"Two":2,"Three":3,"Four":4,"Five":5}

rows = []
for u in urls:
    r = requests.get(u, timeout=10)
    r.raise_for_status()
    r.encoding = "utf-8"
    soup = BeautifulSoup(r.text, "html.parser")

    title = soup.select_one("h1").get_text(strip=True)
    category = soup.select("ul.breadcrumb li a")[-1].get_text(strip=True)

    price_txt = soup.select_one(".price_color").get_text(strip=True)
    price_gbp = float(re.sub(r"[^\d.]", "", price_txt))  # £, Â 등 제거

    rating_word = soup.select_one(".star-rating")["class"][1]
    rating_num = rate_map.get(rating_word)

    avail = soup.select_one(".availability").get_text(" ", strip=True)
    m = re.search(r"(\d+)", avail)
    stock_qty = int(m.group(1)) if m else 0

    rows.append([title, category, price_gbp, rating_num, stock_qty])

df = pd.DataFrame(rows, columns=["title","category","price_gbp","rating","stock_qty"])
df.to_csv("books_100.csv", index=False, encoding="utf-8-sig")
print(df.head(3).to_string(index=False))
print("rows:", len(df))
