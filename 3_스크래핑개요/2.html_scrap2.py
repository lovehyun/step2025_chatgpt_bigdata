import requests
from bs4 import BeautifulSoup

url = "https://quotes.toscrape.com/"
html = requests.get(url, timeout=10).text
soup = BeautifulSoup(html, "html.parser")

quotes = []
for q in soup.select("div.quote")[:10]:
    text = q.select_one("span.text").get_text(strip=True)
    author = q.select_one("small.author").get_text(strip=True)
    quotes.append({"text": text, "author": author})

print(quotes[:3])  # 실행 시 실제 명언/저자 3개 미리보기
