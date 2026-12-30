import pandas as pd
from DataImport import import_data
from ColumnMapping import detect_columns

REQUIRED_COLUMNS = ["sales", "order_date"]

NUMERIC_COLUMNS = [
    "sales", "profit", "quantity",
    "discount", "shipping_cost", "cost"
]

def validate_data(df, mapping):
    df = df[list(mapping.values())].copy()

    df = df.rename(
        columns={source: target for target, source in mapping.items()}
    )

    errors = []
    warnings = []

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        errors.append(f"Missing required columns: {missing}")
        return df, errors, warnings

    if df.empty:
        errors.append("Dataset contains no records")

    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

            invalid = df[col].isna().sum()

            if invalid:
                errors.append(
                    f"{col}: {invalid} missing or invalid values"
                )

    for col in ["order_date", "ship_date"]:
        if col in df.columns:
            df[col] = pd.to_datetime(
                df[col], errors="coerce", format="mixed"
            )

            invalid = df[col].isna().sum()

            if invalid:
                errors.append(
                    f"{col}: {invalid} missing or invalid dates"
                )

    duplicates = df.duplicated().sum()

    if duplicates:
        warnings.append(
            f"{duplicates} potentially duplicate records"
        )

    if (df["sales"] < 0).any():
        warnings.append(
            "Negative sales detected. Check for returns or refunds."
        )

    if "profit" not in df.columns:
        warnings.append("Profit analysis unavailable")

    if "customer_id" not in df.columns:
        warnings.append("Unique customer analysis unavailable")

    if "country" not in df.columns:
        warnings.append("Country-level analysis unavailable")

    if "quantity" not in df.columns:
        warnings.append("Quantity analysis unavailable")

    return df, errors, warnings

if __name__ == "__main__":
    df = import_data("Dataset/global_sales_data.csv")
    mapping = detect_columns(df)

    validated_df, errors, warnings = validate_data(df, mapping)

    print("DYNAMIC DATA VALIDATION")
    print("-" * 50)

    print("Total Records:", len(validated_df))
    print("Available Columns:", len(validated_df.columns))

    print("\nErrors:", len(errors))

    for error in errors:
        print(error)

    print("\nWarnings:", len(warnings))

    for warning in warnings:
        print(warning)

    if not errors:
        print("\nDATA VALIDATION SUCCESSFUL")
    else:
        print("\nDATA REQUIRES CORRECTION")