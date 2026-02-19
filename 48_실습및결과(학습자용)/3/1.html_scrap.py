import requests
from bs4 import BeautifulSoup

url = "https://example.com"  # 대상 웹 페이지 URL

response = requests.get(url)
response.raise_for_status()  # HTTP 오류 발생 시 예외 처리

soup = BeautifulSoup(response.text, "html.parser")

h2_tags = soup.find_all("h2")
print(h2_tags)

for idx, h2 in enumerate(h2_tags, start=1):
    print(f"{idx}. {h2.get_text(strip=True)}")
