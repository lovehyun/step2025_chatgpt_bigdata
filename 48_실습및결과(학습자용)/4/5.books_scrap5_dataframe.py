import requests
from bs4 import BeautifulSoup
import pandas as pd

url = "https://books.toscrape.com/"
res = requests.get(url)
res.encoding = "utf-8"
soup = BeautifulSoup(res.text, "html.parser")

books = soup.select(".product_pod")

# 평점 변환 매핑
rating_map = {
    "One": 1, "Two": 2, "Three": 3,
    "Four": 4, "Five": 5
}

data = []
for book in books:
    title = book.h3.a["title"]
    price = book.select_one(".price_color").text.replace("£", "")
    rating_str = book.select_one(".star-rating")["class"][1]
    rating = rating_map[rating_str]
    data.append([title, float(price), rating])

print(data[:5])
# print(data)

# 리스트 → DataFrame 변환
df = pd.DataFrame(data, columns=["title", "price", "rating"])

print(df.head())   # 상위 5행 확인

# DataFrame → CSV 파일로 저장
output_path = "books_top.csv"
df.to_csv(output_path, index=False, encoding="utf-8-sig")

print(f"CSV 파일 저장 완료: {output_path}")
