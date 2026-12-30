import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from DataImport import import_data
from ColumnMapping import detect_columns
from DynamicValidation import validate_data

def create_features(dates, start_date):
    dates = pd.DatetimeIndex(dates)

    trend = (
        (dates.year - start_date.year) * 12
        + dates.month - start_date.month
    )

    return np.column_stack([
        trend,
        np.sin(2 * np.pi * dates.month / 12),
        np.cos(2 * np.pi * dates.month / 12)
    ])

def forecast_sales(df, months=6):
    monthly = df.groupby(
        df["order_date"].dt.to_period("M")
    )["sales"].sum().sort_index()

    monthly.index = monthly.index.to_timestamp()

    if len(monthly) < 24:
        return None, None, None, "At least 24 months of sales history are required."

    expected_dates = pd.date_range(
        monthly.index.min(),
        monthly.index.max(),
        freq="MS"
    )

    if len(expected_dates) != len(monthly):
        return None, None, None, "Monthly sales history contains gaps."

    start_date = monthly.index.min()

    X = create_features(monthly.index, start_date)
    y = monthly.values

    split = int(len(monthly) * 0.8)

    X_train = X[:split]
    X_test = X[split:]
    y_train = y[:split]
    y_test = y[split:]

    model = LinearRegression()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    metrics = {
        "MAE": mean_absolute_error(y_test, predictions),
        "R2": r2_score(y_test, predictions)
    }

    model.fit(X, y)

    future_dates = pd.date_range(
        monthly.index.max() + pd.offsets.MonthBegin(1),
        periods=months,
        freq="MS"
    )

    future_X = create_features(future_dates, start_date)
    future_predictions = model.predict(future_X)

    forecast = pd.DataFrame({
        "month": future_dates,
        "predicted_revenue": future_predictions
    })

    historical = monthly.reset_index()
    historical.columns = ["month", "revenue"]

    return historical, forecast, metrics, None

if __name__ == "__main__":
    df = import_data("Dataset/global_sales_data.csv")
    mapping = detect_columns(df)

    df, errors, warnings = validate_data(df, mapping)

    if not errors:
        historical, forecast, metrics, error = forecast_sales(df)

        if error:
            print(error)

        else:
            print("SALES FORECASTING SUCCESSFUL")
            print("-" * 60)

            print("Historical Months:", len(historical))

            print("\nMODEL PERFORMANCE")
            print("MAE:", round(metrics["MAE"], 2))
            print("R2 Score:", round(metrics["R2"], 4))

            print("\nNEXT 6 MONTHS REVENUE FORECAST")
            print(forecast.round({"predicted_revenue": 2}).to_string(index=False))

            print("\nTotal Predicted Revenue:")
            print(round(forecast["predicted_revenue"].sum(), 2))

    else:
        print(errors)
