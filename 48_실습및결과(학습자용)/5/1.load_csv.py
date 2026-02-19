import pandas as pd

df = pd.read_csv("books.csv")

summary = df.describe(include="all")  # 수치형, 문자형 데이터 함께 요약
nulls = df.isna().sum().sort_values(ascending=False)

# print(summary)
# print(nulls)

print('--- head ---')
print(df.head(3))
print('--- info ---')
df.info()
