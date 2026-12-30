from DataImport import import_data
from ColumnMapping import detect_columns
from DynamicValidation import validate_data
from FeatureEngineering import engineer_features

def analyze_performance(df, group_columns):
    if isinstance(group_columns, str):
        group_columns = [group_columns]

    if not all(col in df.columns for col in group_columns):
        return None

    metrics = {
        "revenue": ("sales", "sum"),
        "records": ("sales", "size")
    }

    optional_metrics = {
        "profit": ("profit", "sum"),
        "orders": ("order_id", "nunique"),
        "customers": ("customer_id", "nunique"),
        "quantity": ("quantity", "sum"),
        "average_discount": ("discount", "mean"),
        "shipping_cost": ("shipping_cost", "sum"),
        "average_dispatch_days": ("shipping_days", "mean")
    }

    for name, calculation in optional_metrics.items():
        if calculation[0] in df.columns:
            metrics[name] = calculation

    result = df.groupby(
        group_columns, dropna=False
    ).agg(**metrics).reset_index()

    if "profit" in result.columns:
        result["profit_margin"] = (
            result["profit"] /
            result["revenue"].replace(0, float("nan"))
        ) * 100

    if "orders" in result.columns:
        result["average_order_value"] = (
            result["revenue"] /
            result["orders"].replace(0, float("nan"))
        )

    total_revenue = df["sales"].sum()

    result["revenue_share"] = (
        result["revenue"] / total_revenue * 100
        if total_revenue else float("nan")
    )

    return result.sort_values(
        "revenue", ascending=False
    ).reset_index(drop=True)

if __name__ == "__main__":
    df = import_data("Dataset/global_sales_data.csv")
    mapping = detect_columns(df)

    df, errors, warnings = validate_data(df, mapping)

    if not errors:
        df = engineer_features(df)

        analysis_types = {
            "COUNTRY PERFORMANCE": "country",
            "STATE PERFORMANCE": ["country", "state"],
            "PRODUCT PERFORMANCE": "product_name",
            "CATEGORY PERFORMANCE": "category",
            "CUSTOMER SEGMENT PERFORMANCE": "segment",
            "YEARLY PERFORMANCE": "year",
            "MONTHLY PERFORMANCE": "year_month"
        }

        for name, columns in analysis_types.items():
            result = analyze_performance(df, columns)

            print(f"\n{name}")
            print("-" * 80)

            if result is not None:
                print(result.head(5).round(2).to_string(index=False))
            else:
                print("Analysis unavailable")

        print("\nDYNAMIC ANALYTICS SUCCESSFUL")

    else:
        print(errors)