import pandas as pd

df = pd.read_csv("books.csv")

df["scraped_at"] = pd.to_datetime(df.get("scraped_at"), errors="coerce")  # 날짜형으로 변환 (변환이 실패하면 NaT로 변환하고 계속 진행)
df["price_gbp"]  = pd.to_numeric(df.get("price_gbp"), errors="coerce")  # 숫자값으로 변환 (변환이 실패하면 NaN으로 변환하고 계속 진행)
if "category" in df: df["category"] = df["category"].astype("category")  # 범주형 데이터로 정의


# rating을 범주형으로
df["rating"] = df["rating"].astype("category")

print(df.dtypes)
print(df["rating"].value_counts().sort_index())
