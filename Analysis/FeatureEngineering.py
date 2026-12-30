from DataImport import import_data
from ColumnMapping import detect_columns
from DynamicValidation import validate_data

def engineer_features(df):
    df = df.copy()

    if "order_date" in df.columns:
        df["year"] = df["order_date"].dt.year
        df["month"] = df["order_date"].dt.month
        df["month_name"] = df["order_date"].dt.month_name()
        df["quarter"] = df["order_date"].dt.quarter
        df["day_name"] = df["order_date"].dt.day_name()
        df["year_month"] = df["order_date"].dt.strftime("%Y-%m")

    if "ship_date" in df.columns and "order_date" in df.columns:
        df["shipping_days"] = (
            df["ship_date"] - df["order_date"]
        ).dt.days

    if "profit" in df.columns:
        df["profit_margin"] = (
            df["profit"] / df["sales"].replace(0, float("nan"))
        ) * 100

        df["profit_status"] = df["profit"].apply(
            lambda x: "Profitable" if x > 0
            else "Loss" if x < 0
            else "Break-even"
        )

    if "quantity" in df.columns:
        df["revenue_per_unit"] = (
            df["sales"] / df["quantity"].replace(0, float("nan"))
        )

    return df

if __name__ == "__main__":
    df = import_data("Dataset/global_sales_data.csv")
    mapping = detect_columns(df)

    df, errors, warnings = validate_data(df, mapping)

    if not errors:
        original_columns = df.columns.tolist()

        df = engineer_features(df)

        new_columns = [
            col for col in df.columns
            if col not in original_columns
        ]

        print("FEATURE ENGINEERING SUCCESSFUL")
        print("-" * 50)
        print("Total Records:", len(df))
        print("Total Columns:", len(df.columns))
        print("New Features:", len(new_columns))

        print("\nGenerated Features:")

        for col in new_columns:
            print(col)

        print("\nFeature Preview:")
        print(df[new_columns].head().to_string())

    else:
        print(errors)