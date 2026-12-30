import sqlite3
import pandas as pd
from DataImport import import_data
from ColumnMapping import detect_columns
from DynamicValidation import validate_data
from FeatureEngineering import engineer_features

def create_database(df):
    connection = sqlite3.connect(":memory:")

    df.to_sql(
        "sales",
        connection,
        if_exists="replace",
        index=False
    )

    return connection

def execute_query(connection, query):
    return pd.read_sql_query(query, connection)

if __name__ == "__main__":
    df = import_data("Dataset/global_sales_data.csv")
    mapping = detect_columns(df)

    df, errors, warnings = validate_data(df, mapping)

    if not errors:
        df = engineer_features(df)
        connection = create_database(df)

        queries = {
            "BUSINESS OVERVIEW": """
                SELECT
                    COUNT(*) AS total_records,
                    ROUND(SUM(sales), 2) AS total_revenue,
                    ROUND(AVG(sales), 2) AS average_record_revenue
                FROM sales
            """,

            "TOP 5 COUNTRIES": """
                SELECT
                    country,
                    ROUND(SUM(sales), 2) AS revenue,
                    ROUND(SUM(profit), 2) AS profit
                FROM sales
                GROUP BY country
                ORDER BY revenue DESC
                LIMIT 5
            """,

            "YEARLY REVENUE": """
                SELECT
                    year,
                    ROUND(SUM(sales), 2) AS revenue
                FROM sales
                GROUP BY year
                ORDER BY year
            """,

            "TOP 5 LOSS-MAKING PRODUCTS": """
                SELECT
                    product_name,
                    ROUND(SUM(profit), 2) AS total_loss
                FROM sales
                GROUP BY product_name
                HAVING SUM(profit) < 0
                ORDER BY total_loss ASC
                LIMIT 5
            """
        }

        try:
            for name, query in queries.items():
                print(f"\n{name}")
                print("-" * 60)

                result = execute_query(connection, query)
                print(result.to_string(index=False))

            print("\nSQL INTEGRATION SUCCESSFUL")

        finally:
            connection.close()

    else:
        print(errors)