import requests
import pandas as pd

def fetch_comments(post_id: int):
    """Fetch comments from API by postId."""
    url = "https://jsonplaceholder.typicode.com/comments"
    return requests.get(url, params={"postId": post_id}, timeout=10).json()

def process_comments(data: list) -> pd.DataFrame:
    """Convert JSON comments into DataFrame and add basic features."""
    df = pd.DataFrame(data)
    df["length"] = df["body"].str.len()
    df["word_count"] = df["body"].str.split().str.len()
    return df

def save_comments(df: pd.DataFrame, filename: str = "comments_sample.csv") -> None:
    """Save DataFrame to CSV file."""
    df.to_csv(filename, index=False, encoding="utf-8")

if __name__ == "__main__":
    comments = fetch_comments(1)
    df = process_comments(comments)
    save_comments(df)
    print(df.head())
