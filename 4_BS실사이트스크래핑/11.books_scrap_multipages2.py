import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time
import pandas as pd

url = "https://books.toscrape.com/"
books = []

while True:
    res = requests.get(url)
    res.encoding = "utf-8"
    soup = BeautifulSoup(res.text, "html.parser")

    for book in soup.select(".product_pod"):
        title = book.h3.a["title"]
        price = float(book.select_one(".price_color").text.replace("£", ""))
        rating = book.p["class"][1]
        books.append([title, price, rating])

    next_link = soup.select_one(".next a")
    if not next_link:
        break
    url = urljoin(url, next_link["href"])
    time.sleep(1)

df = pd.DataFrame(books, columns=["title", "price", "rating"])
print("총 수집 개수:", len(df))
print(df.head())
