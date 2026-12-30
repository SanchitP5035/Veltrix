import pandas as pd

df = pd.read_csv("Dataset/global_sales_data.csv", encoding="latin1")

print("First 5 Rows:")
print(df.head())

print("\nDataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nDataset Information:")
df.info()

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Rows:")
print(df.duplicated().sum())

print("\nTotal Countries:")
print(df["Country"].nunique())

print("\nTotal States:")
print(df[["Country", "State"]].drop_duplicates().shape[0])

print("\nCountries:")
print(sorted(df["Country"].dropna().unique()))