import pandas as pd

# CSV 불러오기
df = pd.read_csv("comments_sample.csv")

# 각 댓글의 길이(문자 수)와 단어 수를 루프를 돌며 계산
lengths = []
word_counts = []

for body in df["body"]:
    lengths.append(len(body))                # 댓글 길이
    word_counts.append(len(body.split()))    # 단어 수

df["length"] = lengths
df["word_count"] = word_counts

print(df.head())
