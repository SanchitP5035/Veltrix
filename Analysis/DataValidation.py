import pandas as pd

df = pd.read_csv("Dataset/cleaned_global_sales_data.csv")

print("DATA QUALITY REPORT")
print("-" * 50)

print("Total Records:", len(df))
print("Missing Values:", df.isnull().sum().sum())
print("Duplicate Rows:", df.duplicated().sum())
print("Duplicate Row IDs:", df["row_id"].duplicated().sum())
print("Invalid Sales:", (df["sales"] <= 0).sum())
print("Invalid Quantity:", (df["quantity"] <= 0).sum())
print("Invalid Discounts:", ((df["discount"] < 0) | (df["discount"] > 1)).sum())
print("Negative Shipping Days:", (df["shipping_days"] < 0).sum())
print("Negative Shipping Costs:", (df["shipping_cost"] < 0).sum())
print("Countries:", df["country"].nunique())
print("Markets:", df["market"].nunique())
print("Regions:", df["region"].nunique())

print("\nDATASET VALIDATION COMPLETED")