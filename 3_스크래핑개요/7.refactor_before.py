import requests, pandas as pd

url = "https://jsonplaceholder.typicode.com/comments"
comments = requests.get(url, params={"postId": 1}).json()

df = pd.DataFrame(comments)
df["length"] = df["body"].str.len()
df.to_csv("comments_sample.csv", index=False)

print(df.head())
