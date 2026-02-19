import requests
from bs4 import BeautifulSoup

url = "https://quotes.toscrape.com"

response = requests.get(url)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

results = []

quotes = soup.select(".quote")[:10]

for q in quotes:
    text = q.select_one(".text").get_text(strip=True)
    author = q.select_one(".author").get_text(strip=True)
    results.append({"quote": text, "author": author})

for item in results:
    print(item)
