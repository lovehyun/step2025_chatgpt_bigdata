import requests
from bs4 import BeautifulSoup

url = "https://example.com"
html = requests.get(url, timeout=10).text
soup = BeautifulSoup(html, "html.parser")
titles = [t.get_text(strip=True) for t in soup.select("h2")]
print(titles[:5])
