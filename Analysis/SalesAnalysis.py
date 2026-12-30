import pandas as pd
df = pd.read_csv("Dataset/cleaned_global_sales_data.csv")

total_revenue = df["sales"].sum()
total_profit = df["profit"].sum()
total_orders = df["order_id"].nunique()
total_customers = df["customer_id"].nunique()
total_quantity = df["quantity"].sum()

profit_margin = (total_profit / total_revenue) * 100
average_order_value = total_revenue / total_orders

print("SALES & REVENUE INTELLIGENCE")
print("-" * 40)

print(f"Total Revenue: ${total_revenue:,.2f}")
print(f"Total Profit: ${total_profit:,.2f}")
print(f"Total Orders: {total_orders:,}")
print(f"Total Customers: {total_customers:,}")
print(f"Total Quantity Sold: {total_quantity:,}")
print(f"Profit Margin: {profit_margin:.2f}%")
print(f"Average Order Value: ${average_order_value:,.2f}")

category_analysis = df.groupby("category").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    quantity=("quantity", "sum")
)

category_analysis["profit_margin"] = (
    category_analysis["profit"] /
    category_analysis["revenue"]
) * 100

category_analysis = category_analysis.sort_values(
    by="revenue", ascending=False
)

print("\nCATEGORY-WISE PERFORMANCE")
print("-" * 50)
print(category_analysis.round(2))

subcategory_analysis = df.groupby(
    ["category", "sub-category"]
).agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    quantity=("quantity", "sum"),
    average_discount=("discount", "mean")
)

subcategory_analysis["profit_margin"] = (
    subcategory_analysis["profit"] /
    subcategory_analysis["revenue"]
) * 100

subcategory_analysis["average_discount"] *= 100

subcategory_analysis = subcategory_analysis.sort_values(
    by="profit", ascending=True
)

print("\nSUB-CATEGORY PERFORMANCE")
print("-" * 60)
print(subcategory_analysis.round(2).to_string())
region_analysis = df.groupby("region").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique"),
    customers=("customer_id", "nunique"),
    average_discount=("discount", "mean")
)

region_analysis["profit_margin"] = (
    region_analysis["profit"] /
    region_analysis["revenue"]
) * 100

region_analysis["average_discount"] *= 100

region_analysis = region_analysis.sort_values(
    by="profit", ascending=False
)

print("\nREGIONAL PERFORMANCE")
print("-" * 60)
print(region_analysis.round(2).to_string())
yearly_analysis = df.groupby("year").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique"),
    customers=("customer_id", "nunique")
)

yearly_analysis["profit_margin"] = (
    yearly_analysis["profit"] /
    yearly_analysis["revenue"]
) * 100

yearly_analysis["revenue_growth"] = (
    yearly_analysis["revenue"].pct_change() * 100
)

yearly_analysis["profit_growth"] = (
    yearly_analysis["profit"].pct_change() * 100
)

print("\nYEARLY PERFORMANCE")
print("-" * 70)
print(yearly_analysis.round(2).to_string())
monthly_analysis = df.groupby(
    ["month", "month_name"]
).agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique")
)

monthly_analysis["profit_margin"] = (
    monthly_analysis["profit"] /
    monthly_analysis["revenue"]
) * 100

monthly_analysis = monthly_analysis.sort_index()

print("\nMONTHLY PERFORMANCE")
print("-" * 60)
print(monthly_analysis.round(2).to_string())
discount_analysis = df.groupby("discount").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    transactions=("row_id", "count")
)

discount_analysis["profit_margin"] = (
    discount_analysis["profit"] /
    discount_analysis["revenue"]
) * 100

discount_analysis.index = discount_analysis.index * 100

print("\nDISCOUNT IMPACT ANALYSIS")
print("-" * 60)
print(discount_analysis.round(2).to_string())

correlation = df["discount"].corr(df["profit"])

print(f"\nDiscount-Profit Correlation: {correlation:.4f}")

state_analysis = df.groupby(["country", "state"]).agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique"),
    average_discount=("discount", "mean")
)

state_analysis["profit_margin"] = (
    state_analysis["profit"] /
    state_analysis["revenue"]
) * 100

state_analysis["average_discount"] *= 100

state_analysis = state_analysis.sort_values(
    by="profit", ascending=False
)

print("\nTOP 10 PROFITABLE STATES")
print("-" * 60)
print(state_analysis.head(10).round(2).to_string())

print("\nBOTTOM 10 STATES BY PROFIT")
print("-" * 60)
print(state_analysis.tail(10).round(2).to_string())

print("\nNumber of Loss-Making States:")
print((state_analysis["profit"] < 0).sum())
country_analysis = df.groupby("country").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique"),
    customers=("customer_id", "nunique"),
    quantity=("quantity", "sum"),
    average_discount=("discount", "mean")
)

country_analysis["profit_margin"] = (
    country_analysis["profit"] /
    country_analysis["revenue"]
) * 100

country_analysis["revenue_share"] = (
    country_analysis["revenue"] /
    total_revenue
) * 100

country_analysis["average_discount"] *= 100

country_analysis = country_analysis.sort_values(
    by="revenue", ascending=False
)

print("\nTOP 10 COUNTRIES BY REVENUE")
print("-" * 80)
print(country_analysis.head(10).round(2).to_string())

print("\nTOP 10 COUNTRIES BY PROFIT")
print("-" * 80)
print(country_analysis.nlargest(10, "profit").round(2).to_string())

print("\nTOP 10 LOSS-MAKING COUNTRIES")
print("-" * 80)
print(country_analysis[country_analysis["profit"] < 0].nsmallest(10, "profit").round(2).to_string())

print("\nNumber of Loss-Making Countries:")
print((country_analysis["profit"] < 0).sum())
market_analysis = df.groupby("market").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique"),
    customers=("customer_id", "nunique"),
    countries=("country", "nunique"),
    shipping_cost=("shipping_cost", "sum")
)

market_analysis["profit_margin"] = (
    market_analysis["profit"] /
    market_analysis["revenue"]
) * 100

market_analysis["revenue_share"] = (
    market_analysis["revenue"] /
    total_revenue
) * 100

market_analysis = market_analysis.sort_values(
    by="revenue", ascending=False
)

print("\nGLOBAL MARKET PERFORMANCE")
print("-" * 80)
print(market_analysis.round(2).to_string())

city_analysis = df.groupby(["country", "state", "city"]).agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique"),
    customers=("customer_id", "nunique"),
    quantity=("quantity", "sum"),
    average_discount=("discount", "mean")
)

city_analysis["profit_margin"] = (
    city_analysis["profit"] /
    city_analysis["revenue"]
) * 100

city_analysis["average_discount"] *= 100

city_analysis = city_analysis.sort_values(
    by="revenue", ascending=False
)

print("\nTOP 10 CITIES BY REVENUE")
print("-" * 80)
print(city_analysis.head(10).round(2).to_string())

print("\nTOP 10 CITIES BY PROFIT")
print("-" * 80)
print(city_analysis.nlargest(10, "profit").round(2).to_string())

print("\nTOP 10 LOSS-MAKING CITIES")
print("-" * 80)
print(city_analysis[city_analysis["profit"] < 0].nsmallest(10, "profit").round(2).to_string())

print("\nTotal Cities:", len(city_analysis))

print("\nLoss-Making Cities:")
print((city_analysis["profit"] < 0).sum())

shipping_analysis = df.groupby("ship_mode").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique"),
    total_shipping_cost=("shipping_cost", "sum"),
    average_shipping_days=("shipping_days", "mean")
)

shipping_analysis["shipping_cost_per_order"] = (
    shipping_analysis["total_shipping_cost"] /
    shipping_analysis["orders"]
)

shipping_analysis["shipping_cost_percentage"] = (
    shipping_analysis["total_shipping_cost"] /
    shipping_analysis["revenue"]
) * 100

shipping_analysis["profit_margin"] = (
    shipping_analysis["profit"] /
    shipping_analysis["revenue"]
) * 100

shipping_analysis = shipping_analysis.sort_values(
    by="revenue", ascending=False
)

print("\nSHIPPING AND LOGISTICS PERFORMANCE")
print("-" * 80)
print(shipping_analysis.round(2).to_string())

print("\nTotal Global Shipping Cost:")
print(f"${df['shipping_cost'].sum():,.2f}")

print("\nAverage Shipping Days:")
print(round(df["shipping_days"].mean(), 2))

priority_analysis = df.groupby("order_priority").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique"),
    quantity=("quantity", "sum"),
    shipping_cost=("shipping_cost", "sum"),
    average_shipping_days=("shipping_days", "mean")
)

priority_analysis["profit_margin"] = (
    priority_analysis["profit"] /
    priority_analysis["revenue"]
) * 100

priority_analysis["average_order_value"] = (
    priority_analysis["revenue"] /
    priority_analysis["orders"]
)

priority_analysis["shipping_cost_per_order"] = (
    priority_analysis["shipping_cost"] /
    priority_analysis["orders"]
)

priority_analysis = priority_analysis.reindex(
    ["Critical", "High", "Medium", "Low"]
)

print("\nORDER PRIORITY PERFORMANCE")
print("-" * 80)
print(priority_analysis.round(2).to_string())

customer_analysis = df.groupby(["customer_id", "customer_name"]).agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique"),
    quantity=("quantity", "sum"),
    countries=("country", "nunique")
)

customer_analysis["average_order_value"] = (
    customer_analysis["revenue"] /
    customer_analysis["orders"]
)

customer_analysis["profit_margin"] = (
    customer_analysis["profit"] /
    customer_analysis["revenue"]
) * 100

customer_analysis = customer_analysis.sort_values(
    by="revenue", ascending=False
)

print("\nTOP 10 CUSTOMERS BY REVENUE")
print("-" * 80)
print(customer_analysis.head(10).round(2).to_string())

print("\nTOP 10 CUSTOMERS BY PROFIT")
print("-" * 80)
print(customer_analysis.nlargest(10, "profit").round(2).to_string())

print("\nTOP 10 LOSS-MAKING CUSTOMERS")
print("-" * 80)
print(customer_analysis[customer_analysis["profit"] < 0].nsmallest(10, "profit").round(2).to_string())

print("\nRepeat Customers:")
print((customer_analysis["orders"] > 1).sum())

print("\nLoss-Making Customers:")
print((customer_analysis["profit"] < 0).sum())

segment_analysis = df.groupby("segment").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    customers=("customer_id", "nunique"),
    orders=("order_id", "nunique"),
    quantity=("quantity", "sum"),
    average_discount=("discount", "mean")
)

segment_analysis["profit_margin"] = (
    segment_analysis["profit"] /
    segment_analysis["revenue"]
) * 100

segment_analysis["revenue_share"] = (
    segment_analysis["revenue"] /
    total_revenue
) * 100

segment_analysis["average_order_value"] = (
    segment_analysis["revenue"] /
    segment_analysis["orders"]
)

segment_analysis["average_discount"] *= 100

segment_analysis = segment_analysis.sort_values(
    by="revenue", ascending=False
)

print("\nCUSTOMER SEGMENT PERFORMANCE")
print("-" * 80)
print(segment_analysis.round(2).to_string())