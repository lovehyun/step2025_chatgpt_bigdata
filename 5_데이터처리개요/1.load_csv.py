import pandas as pd

df = pd.read_csv("books.csv")
summary = df.describe(include="all")  # 수치형, 문자형 데이터 함께 요약
nulls = df.isna().sum().sort_values(ascending=False)

print(summary)
print(nulls)

# summary.to_csv("summary.csv", encoding="utf-8-sig")
# nulls.to_csv("nulls.csv", header=["null_count"], encoding="utf-8-sig")

print('--- head ---')
print(df.head(3))

print('--- info ---')
df.info()
