import requests, pandas as pd

comments = requests.get(
    "https://jsonplaceholder.typicode.com/comments", params={"postId": 1}, timeout=10
).json()

dfc = pd.DataFrame(comments)
dfc.to_csv("comments_sample.csv", index=False, encoding="utf-8")
print(dfc.head())
