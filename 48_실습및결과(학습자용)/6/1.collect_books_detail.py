import requests
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin


BASE_URL = "https://books.toscrape.com/"
CATALOGUE_URL = "https://books.toscrape.com/catalogue/page-{}.html"


def collect_book_urls(start_page: int, end_page: int) -> list[str]:
    """
    books.toscrape.com catalogue 페이지에서
    개별 도서 상세 페이지 URL을 수집한다.
    """
    book_urls = []

    for page in range(start_page, end_page + 1):
        url = CATALOGUE_URL.format(page)
        response = requests.get(url)
        response.encoding = "utf-8"

        soup = BeautifulSoup(response.text, "html.parser")
        books = soup.select(".product_pod h3 a")

        for book in books:
            relative_url = book.get("href")
            full_url = urljoin(BASE_URL + "catalogue/", relative_url)
            book_urls.append(full_url)

    return book_urls


def save_urls_to_csv(urls: list[str], filename: str) -> None:
    """
    도서 URL 리스트를 CSV 파일로 저장한다.
    """
    df = pd.DataFrame({"book_url": urls})
    df.to_csv(filename, index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    book_urls_100 = collect_book_urls(start_page=1, end_page=5)

    print(f"수집된 도서 수: {len(book_urls_100)}")

    save_urls_to_csv(
        urls=book_urls_100,
        filename="books_url_100.csv"
    )
