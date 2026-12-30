from DataImport import import_data
from ColumnMapping import detect_columns
from DynamicValidation import validate_data
from FeatureEngineering import engineer_features

def calculate_dynamic_kpis(df):
    kpis = {}

    revenue = float(df["sales"].sum())

    kpis["Total Revenue"] = revenue
    kpis["Total Transactions"] = len(df)

    if "profit" in df.columns:
        profit = float(df["profit"].sum())

        kpis["Total Profit"] = profit
        kpis["Profit Margin (%)"] = (
            profit / revenue * 100 if revenue else None
        )

        kpis["Loss-Making Transactions"] = int(
            (df["profit"] < 0).sum()
        )

    if "order_id" in df.columns:
        orders = df["order_id"].nunique()

        kpis["Total Orders"] = orders
        kpis["Average Order Value"] = (
            revenue / orders if orders else None
        )

    if "customer_id" in df.columns:
        kpis["Total Customers"] = df["customer_id"].nunique()

    if "quantity" in df.columns:
        kpis["Total Units Sold"] = float(df["quantity"].sum())

    if "country" in df.columns:
        kpis["Total Countries"] = df["country"].nunique()

    if "product_id" in df.columns:
        kpis["Total Products"] = df["product_id"].nunique()

    if "shipping_cost" in df.columns:
        kpis["Total Shipping Cost"] = float(
            df["shipping_cost"].sum()
        )

    if "shipping_days" in df.columns:
        kpis["Average Dispatch Days"] = float(
            df["shipping_days"].mean()
        )

    return kpis

if __name__ == "__main__":
    df = import_data("Dataset/global_sales_data.csv")
    mapping = detect_columns(df)

    df, errors, warnings = validate_data(df, mapping)

    if not errors:
        df = engineer_features(df)

        kpis = calculate_dynamic_kpis(df)

        print("DYNAMIC BUSINESS KPIs")
        print("-" * 50)

        for name, value in kpis.items():
            if value is None:
                print(f"{name}: Unavailable")
            else:
                print(f"{name}: {value:,.2f}")

        print("\nTotal KPIs Generated:", len(kpis))

        print("\nLIMITED DATASET TEST")
        print("-" * 50)

        limited_df = df[["sales", "order_date"]]

        for name, value in calculate_dynamic_kpis(limited_df).items():
            print(f"{name}: {value:,.2f}")

    else:
        print(errors)