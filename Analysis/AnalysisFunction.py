import pandas as pd

def load_data():
    return pd.read_csv("Dataset/cleaned_global_sales_data.csv")

def calculate_kpis(df):
    revenue = df["sales"].sum()
    profit = df["profit"].sum()
    orders = df["order_id"].nunique()
    customers = df["customer_id"].nunique()
    quantity = df["quantity"].sum()

    return {
        "total_revenue": revenue,
        "total_profit": profit,
        "total_orders": orders,
        "total_customers": customers,
        "total_quantity": quantity,
        "profit_margin": (profit / revenue) * 100 if revenue else 0,
        "average_order_value": revenue / orders if orders else 0,
        "total_shipping_cost": df["shipping_cost"].sum(),
        "average_shipping_days": df["shipping_days"].mean() if len(df) else 0
    }

def filter_data(df, column, value):
    return df[df[column] == value]

if __name__ == "__main__":
    df = load_data()

    print("GLOBAL KPIs")
    print(calculate_kpis(df))

    india_data = filter_data(df, "country", "India")

    print("\nINDIA KPIs")
    print(calculate_kpis(india_data))