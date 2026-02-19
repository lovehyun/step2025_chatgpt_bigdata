import csv
import requests
from bs4 import BeautifulSoup

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def parse_book(url: str) -> dict:
    res = requests.get(url)
    res.encoding = "utf-8"
    soup = BeautifulSoup(res.text, "html.parser")

    title = soup.select_one("h1").text
    category = soup.select("ul.breadcrumb li a")[2].text
    price = float(soup.select_one(".price_color").text[1:])
    rating = RATING_MAP[soup.select_one(".star-rating")["class"][1]]
    stock_text = soup.select_one(".instock.availability").text
    stock_qty = int("".join(filter(str.isdigit, stock_text)))

    return {
        "title": title,
        "category": category,
        "price_gbp": price,
        "rating": rating,
        "stock_qty": stock_qty,
    }


with open("books_url_100.csv", newline="", encoding="utf-8") as f:
    urls = [row[next(iter(row))] for row in csv.DictReader(f)]

total = len(urls)
rows = []

for i, url in enumerate(urls, 1):
    rows.append(parse_book(url))
    if i % 10 == 0 or i == total:
        print(f"{i} / {total}")

with open("books_100.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(
        f, fieldnames=["title", "category", "price_gbp", "rating", "stock_qty"]
    )
    writer.writeheader()
    writer.writerows(rows)

print(f"처리 완료 rows 수: {len(rows)}")
