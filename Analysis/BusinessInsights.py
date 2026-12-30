from DataImport import import_data
from ColumnMapping import detect_columns
from DynamicValidation import validate_data
from FeatureEngineering import engineer_features
from DynamicAnalytics import analyze_performance

def generate_insights(df):
    insights = []

    if df.empty:
        return insights

    revenue = df["sales"].sum()

    if "profit" in df.columns:
        profit = df["profit"].sum()

        if revenue > 0:
            margin = profit / revenue * 100

            insights.append({
                "type": "Performance",
                "title": "Overall Profitability",
                "message": f"Overall profit margin is {margin:.2f}%.",
                "recommendation": "Monitor margins alongside revenue growth."
            })

        losses = df[df["profit"] < 0]

        if not losses.empty:
            insights.append({
                "type": "Warning",
                "title": "Loss-Making Transactions",
                "message": f"{len(losses):,} records generated a combined loss of {abs(losses['profit'].sum()):,.2f}.",
                "recommendation": "Review pricing, discounts and product costs."
            })

    analysis_fields = {
        "country": "Country",
        "category": "Category",
        "product_name": "Product",
        "segment": "Customer Segment"
    }

    for column, label in analysis_fields.items():
        if column not in df.columns:
            continue

        result = analyze_performance(
            df.dropna(subset=[column]), column
        )

        if result is None or result.empty:
            continue

        best = result.iloc[0]

        insights.append({
            "type": "Opportunity",
            "title": f"Leading {label}",
            "message": f"{best[column]} generated revenue of {best['revenue']:,.2f}.",
            "recommendation": "Evaluate demand, profitability and expansion potential."
        })

        if "profit" in result.columns:
            loss_makers = result[result["profit"] < 0]

            if not loss_makers.empty:
                worst = loss_makers.nsmallest(1, "profit").iloc[0]

                insights.append({
                    "type": "Warning",
                    "title": f"Loss-Making {label}",
                    "message": f"{worst[column]} generated a net loss of {abs(worst['profit']):,.2f}.",
                    "recommendation": "Investigate costs, pricing and operating conditions."
                })

    if "discount" in df.columns and "profit" in df.columns:
        correlation = df["discount"].corr(df["profit"])

        if correlation < -0.2:
            insights.append({
                "type": "Warning",
                "title": "Discount Impact",
                "message": f"Discount and profit have a negative correlation of {correlation:.2f}.",
                "recommendation": "Review discount policies and test their impact on profitability."
            })

    return insights

if __name__ == "__main__":
    df = import_data("Dataset/global_sales_data.csv")
    mapping = detect_columns(df)

    df, errors, warnings = validate_data(df, mapping)

    if not errors:
        df = engineer_features(df)

        insights = generate_insights(df)

        print("AUTOMATED BUSINESS INTELLIGENCE")
        print("=" * 60)

        for i, insight in enumerate(insights, 1):
            print(f"\n{i}. {insight['title']}")
            print("Type:", insight["type"])
            print("Insight:", insight["message"])
            print("Recommendation:", insight["recommendation"])
            print("-" * 60)

        print("\nTotal Insights Generated:", len(insights))

    else:
        print(errors)