import requests
import pandas as pd

url = "https://jsonplaceholder.typicode.com/comments"
params = {"postId": 1}

response = requests.get(url, params=params)
response.raise_for_status()

data = response.json()

df = pd.DataFrame(data)

df.to_csv("comments_sample.csv", index=False, encoding="utf-8-sig")

print(df.head())
