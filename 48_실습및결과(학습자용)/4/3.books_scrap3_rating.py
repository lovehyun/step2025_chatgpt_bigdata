import requests
from bs4 import BeautifulSoup

url = "https://books.toscrape.com/"
res = requests.get(url)
res.encoding = "utf-8"  # 인코딩 문제 해결
soup = BeautifulSoup(res.text, "html.parser")

books = soup.select(".product_pod")

# 평점 변환 매핑
rating_map = {
    "One": 1, "Two": 2, "Three": 3,
    "Four": 4, "Five": 5
}

# BeautifulSoup에서 평점 추출
for book in books[:5]:
    title = book.h3.a["title"]
    price = book.select_one(".price_color").text
    rating_str = book.select_one(".star-rating")["class"][1]
    # print(book.select_one(".star-rating")["class"])
    rating = rating_map[rating_str]
    print(title, price, rating)
