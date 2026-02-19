import requests
from bs4 import BeautifulSoup

url = "https://books.toscrape.com/"
res = requests.get(url)
soup = BeautifulSoup(res.text, "html.parser")

books = soup.select(".product_pod")
# print(len(books))
for book in books[:5]:
    title = book.h3.a["title"]
    price = book.select_one(".price_color").text
    print(title, price)
