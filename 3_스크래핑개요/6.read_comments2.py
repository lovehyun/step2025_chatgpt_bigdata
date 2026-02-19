import pandas as pd

df = pd.read_csv("comments_sample.csv")

# 효율적 코드: Pandas 문자열 메서드와 벡터화 연산 활용
df["length"] = df["body"].str.len()
df["word_count"] = df["body"].str.split().str.len()

print(df)
