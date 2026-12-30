import streamlit as st
import plotly.express as px
from DynamicAnalytics import analyze_performance

def show_sales_analytics(df):

    st.subheader("Advanced Sales Analytics")

    filters = st.columns(3)

    fields = {
        "year": "Year",
        "market": "Market",
        "category": "Category"
    }

    for i, (column, label) in enumerate(fields.items()):

        if column in df.columns:

            options = sorted(
                df[column].dropna().unique().tolist()
            )

            selected = filters[i].multiselect(
                label,
                options,
                key=f"sales_{column}"
            )

            if selected:
                df = df[df[column].isin(selected)]

    if df.empty:
        st.warning("No records match the selected filters.")
        return

    st.divider()

    st.subheader("Annual Business Performance")

    yearly = analyze_performance(df, "year")

    if yearly is not None:

        yearly = yearly.sort_values("year")

        previous = yearly["revenue"].shift(1)

        yearly["revenue_growth"] = (
            (yearly["revenue"] - previous)
            / previous.replace(0, float("nan")) * 100
        )

        yearly.loc[
            yearly["year"].diff() != 1,
            "revenue_growth"
        ] = float("nan")

        metrics = ["revenue"]

        if "profit" in yearly.columns:
            metrics.append("profit")

        fig = px.bar(
            yearly,
            x="year",
            y=metrics,
            barmode="group",
            title="Annual Revenue and Profit"
        )

        st.plotly_chart(fig, use_container_width=True)

        fig = px.line(
            yearly,
            x="year",
            y="revenue_growth",
            markers=True,
            title="Year-over-Year Revenue Growth"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            yearly.round(2),
            use_container_width=True
        )

    st.divider()

    st.subheader("Seasonal Sales Performance")

    if "month" in df.columns:

        monthly = analyze_performance(
            df, ["month", "month_name"]
        )

        monthly = monthly.sort_values("month")

        fig = px.bar(
            monthly,
            x="month_name",
            y="revenue",
            color="revenue",
            title="Revenue by Calendar Month"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "Revenue is combined across the selected years."
        )

    if "year" in df.columns and "month" in df.columns:

        heatmap = df.pivot_table(
            index="year",
            columns="month",
            values="sales",
            aggfunc="sum"
        )

        fig = px.imshow(
            heatmap,
            aspect="auto",
            color_continuous_scale="Blues",
            title="Monthly Revenue Heatmap",
            labels={
                "x": "Month",
                "y": "Year",
                "color": "Revenue"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    if "market" in df.columns:

        st.divider()

        st.subheader("Market Performance")

        market = analyze_performance(df, "market")

        fig = px.bar(
            market,
            x="market",
            y="revenue",
            color="market",
            title="Revenue by Market"
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            market.round(2),
            use_container_width=True
        )

    if "discount" in df.columns:

        st.divider()

        st.subheader("Discount Analysis")

        discount = analyze_performance(df, "discount")

        discount = discount.sort_values("discount")

        discount["discount_percentage"] = (
            discount["discount"] * 100
        )

        if "profit" in discount.columns:

            correlation = df["discount"].corr(df["profit"])

            st.metric(
                "Discount-Profit Correlation",
                f"{correlation:.2f}" if correlation == correlation else "N/A"
            )

            fig = px.bar(
                discount,
                x="discount_percentage",
                y="profit",
                color="profit",
                color_continuous_scale="RdYlGn",
                color_continuous_midpoint=0,
                title="Profit at Different Discount Levels"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.caption(
                "Correlation does not establish causation."
            )

        fig = px.line(
            discount,
            x="discount_percentage",
            y="revenue",
            markers=True,
            title="Revenue at Different Discount Levels"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            discount.round(2),
            use_container_width=True
        )