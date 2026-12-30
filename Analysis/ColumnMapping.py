from DataImport import import_data

COLUMN_ALIASES = {
    "sales": ["sales", "revenue", "sales_amount", "total_amount", "net_sales"],
    "profit": ["profit", "net_profit", "earnings"],
    "order_id": ["order_id", "invoice_id", "invoice_number", "transaction_id"],
    "order_date": ["order_date", "invoice_date", "purchase_date", "sales_date", "date"],
    "quantity": ["quantity", "qty", "units", "units_sold"],
    "customer_id": ["customer_id", "client_id", "buyer_id"],
    "customer_name": ["customer_name", "client_name", "buyer", "customer"],
    "product_name": ["product_name", "product", "item_name", "item"],
    "product_id": ["product_id", "item_id", "sku"],
    "category": ["category", "product_category"],
    "sub_category": ["sub_category", "subcategory"],
    "country": ["country", "country_name"],
    "state": ["state", "province"],
    "city": ["city", "city_name"],
    "region": ["region", "sales_region"],
    "market": ["market", "sales_market"],
    "discount": ["discount", "discount_rate", "discount_percentage"],
    "segment": ["segment", "customer_segment"],
    "ship_date": ["ship_date", "shipping_date", "dispatch_date"],
    "ship_mode": ["ship_mode", "shipping_method", "shipping_mode"],
    "shipping_cost": ["shipping_cost", "freight_cost", "delivery_cost"],
    "order_priority": ["order_priority", "priority"],
    "cost": ["cost", "total_cost", "cost_of_goods_sold", "cogs"]
}

def detect_columns(df):
    mapping = {}

    for target, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in df.columns:
                mapping[target] = alias
                break

    return mapping

if __name__ == "__main__":
    df = import_data("Dataset/global_sales_data.csv")

    mapping = detect_columns(df)

    print("INTELLIGENT COLUMN MAPPING")
    print("-" * 50)

    for target, source in mapping.items():
        print(f"{source} -> {target}")

    print("\nTotal Mapped Columns:", len(mapping))

    print("\nUnmapped Columns:")
    print([col for col in df.columns if col not in mapping.values()])

    print("\nUnavailable Fields:")
    print([col for col in COLUMN_ALIASES if col not in mapping])