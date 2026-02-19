import pandas as pd
df = pd.read_csv("comments_sample.csv")

# 비효율적 코드: 각 댓글 길이와 단어 수를 계산
lengths = []
word_counts = []

for body in df["body"]:
    body_str = str(body)
    lengths.append(len(body))
    word_counts.append(len(body_str.split()))
    
df["length"] = lengths
df["word_count"] = word_counts

print(df)
