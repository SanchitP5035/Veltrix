import pandas as pd

df = pd.read_csv("Dataset/global_sales_data.csv", encoding="latin1")

df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

df = df.drop(columns=["postal_code"])

df["order_date"] = pd.to_datetime(df["order_date"], format="%m/%d/%Y")
df["ship_date"] = pd.to_datetime(df["ship_date"], format="%m/%d/%Y")

df["year"] = df["order_date"].dt.year
df["month"] = df["order_date"].dt.month
df["month_name"] = df["order_date"].dt.month_name()

df["shipping_days"] = (df["ship_date"] - df["order_date"]).dt.days

df.to_csv("Dataset/cleaned_global_sales_data.csv", index=False)

print(df.head())

print("\nDataset Shape:", df.shape)

print("\nMissing Values:", df.isnull().sum().sum())

print("\nTotal Countries:", df["country"].nunique())

print("\nCleaned global dataset saved successfully!")