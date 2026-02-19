import requests
from bs4 import BeautifulSoup

base_url = "https://books.toscrape.com/catalogue/page-{}.html"
books = []

for page in range(1, 6):  # 5페이지 예시
    url = base_url.format(page)
    res = requests.get(url)
    res.encoding = "utf-8"
    soup = BeautifulSoup(res.text, "html.parser")

    for book in soup.select(".product_pod"):
        title = book.h3.a["title"]
        price = book.select_one(".price_color").text.replace("£", "")
        rating = book.p["class"][1]
        books.append([title, float(price), rating])

print(len(books), "books collected")
