import requests
from bs4 import BeautifulSoup

url = "https://books.toscrape.com/"
res = requests.get(url)
res.encoding = "utf-8"  # 인코딩 문제 해결
soup = BeautifulSoup(res.text, "html.parser")

books = soup.select(".product_pod")
for book in books[:5]:
    title = book.h3.a["title"]
    price = book.select_one(".price_color").text
    print(title, price)
