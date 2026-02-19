import requests
import pandas as pd

def fetch_comments(post_id: int):
    """Fetch comments from API by postId"""
    url = "https://jsonplaceholder.typicode.com/comments"
    return requests.get(url, params={"postId": post_id}).json()

def process_comments(data: list) -> pd.DataFrame:
    """Convert JSON comments into DataFrame and add length column"""
    df = pd.DataFrame(data)
    df["length"] = df["body"].str.len()
    return df

def save_comments(df: pd.DataFrame, filename: str = "comments_sample.csv") -> None:
    """Save DataFrame to CSV file"""
    df.to_csv(filename, index=False, encoding="utf-8")

# 실행 흐름
comments = fetch_comments(1)
df = process_comments(comments)
save_comments(df)

print(df.head())
