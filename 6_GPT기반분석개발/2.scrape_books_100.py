# 6_2_scrape_books_100.py
# 너는 데이터 분석 전문가야.
# books.toscrape.com에서 catalogue/page-1~5.html (총 100권)을 수집해서
# books_100.csv를 만들 파이썬 스크립트를 작성해줘.
#
# 필수 컬럼: title, category, price_gbp, rating(1~5), stock_qty
# 제약:
# - requests + bs4만 사용
# - 코드 40줄 이내
# - CSV는 utf-8-sig로 저장
# - 실행 후 rows 개수 출력


import re, pandas as pd, requests
from bs4 import BeautifulSoup

urls = pd.read_csv("book_urls_100.csv")["detail_url"].tolist()
rate_map = {"One":1,"Two":2,"Three":3,"Four":4,"Five":5}

rows = []
for u in urls:
    soup = BeautifulSoup(requests.get(u).text, "html.parser")
    title = soup.select_one("h1").get_text(strip=True)
    category = soup.select("ul.breadcrumb li a")[-1].get_text(strip=True)
    price_gbp = float(soup.select_one(".price_color").get_text(strip=True).replace("£",""))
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
