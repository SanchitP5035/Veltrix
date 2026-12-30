import streamlit as st
import plotly.express as px
from DynamicKPIs import calculate_dynamic_kpis
from DynamicAnalytics import analyze_performance

def show_dashboard(df):

    st.subheader("Business Performance Overview")

    filters = st.columns(3)

    filter_fields = {
        "year": "Year",
        "country": "Country",
        "category": "Category"
    }

    for i, (column, label) in enumerate(filter_fields.items()):

        if column in df.columns:

            options = sorted(df[column].dropna().unique().tolist())

            selected = filters[i].multiselect(
                label,
                options,
                key=f"dashboard_{column}"
            )

            if selected:
                df = df[df[column].isin(selected)]

    if df.empty:
        st.warning("No records match the selected filters.")
        return

    kpis = calculate_dynamic_kpis(df)

    st.divider()

    primary_metrics = [
        "Total Revenue",
        "Total Profit",
        "Total Orders",
        "Profit Margin (%)"
    ]

    cols = st.columns(4)

    for col, metric in zip(cols, primary_metrics):

        value = kpis.get(metric)

        if value is None:
            display = "N/A"
        elif metric == "Profit Margin (%)":
            display = f"{value:.2f}%"
        elif metric == "Total Orders":
            display = f"{value:,}"
        else:
            display = f"{value:,.2f}"

        col.metric(metric, display)

    secondary_metrics = [
        "Total Customers",
        "Total Units Sold",
        "Average Order Value",
        "Total Countries"
    ]

    cols = st.columns(4)

    for col, metric in zip(cols, secondary_metrics):

        value = kpis.get(metric)

        if value is None:
            display = "N/A"
        elif metric == "Average Order Value":
            display = f"{value:,.2f}"
        else:
            display = f"{value:,.0f}"

        col.metric(metric, display)

    st.divider()

    st.subheader("Revenue Performance")

    monthly = analyze_performance(df, "year_month")

    if monthly is not None:

        monthly = monthly.sort_values("year_month")

        metrics = ["revenue"]

        if "profit" in monthly.columns:
            metrics.append("profit")

        fig = px.line(
            monthly,
            x="year_month",
            y=metrics,
            markers=True,
            title="Monthly Revenue and Profit Trends",
            labels={
                "year_month": "Month",
                "value": "Amount",
                "variable": "Metric"
            }
        )

        fig.update_layout(hovermode="x unified")

        st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)

    if "category" in df.columns:

        category = analyze_performance(df, "category")

        fig = px.bar(
            category,
            x="category",
            y="revenue",
            color="category",
            title="Revenue by Category"
        )

        fig.update_layout(showlegend=False)

        left.plotly_chart(fig, use_container_width=True)

    if "country" in df.columns:

        country = analyze_performance(df, "country").head(10)

        fig = px.bar(
            country.sort_values("revenue"),
            x="revenue",
            y="country",
            orientation="h",
            color="revenue",
            title="Top 10 Countries by Revenue",
            color_continuous_scale="Blues"
        )

        right.plotly_chart(fig, use_container_width=True)

    if "profit" in df.columns and "category" in df.columns:

        category = analyze_performance(df, "category")

        fig = px.bar(
            category,
            x="category",
            y="profit",
            color="profit",
            title="Category Profitability",
            color_continuous_scale="RdYlGn",
            color_continuous_midpoint=0
        )

        st.plotly_chart(fig, use_container_width=True)

    with st.expander("View Filtered Business Records"):

        st.dataframe(df, use_container_width=True)