import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from SalesForecasting import forecast_sales

def show_sales_forecasting(df):

    st.subheader("Predictive Sales Intelligence")

    st.write(
        "Forecast future business revenue using historical sales patterns."
    )

    if "order_date" not in df.columns or "sales" not in df.columns:
        st.warning("Sales and order date information is required.")
        return

    filters = st.columns(2)

    fields = {
        "country": "Country",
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
                key=f"forecast_{column}"
            )

            if selected:
                df = df[df[column].isin(selected)]

    if df.empty:
        st.warning("No records match the selected filters.")
        return

    months = st.slider(
        "Forecast Duration (Months)",
        min_value=3,
        max_value=12,
        value=6
    )

    historical, forecast, metrics, error = forecast_sales(
        df, months
    )

    if error:
        st.warning(error)
        return

    st.divider()

    cols = st.columns(4)

    cols[0].metric(
        "Predicted Total Revenue",
        f"{forecast['predicted_revenue'].sum():,.2f}"
    )

    cols[1].metric(
        "Average Monthly Forecast",
        f"{forecast['predicted_revenue'].mean():,.2f}"
    )

    cols[2].metric(
        "Historical Months",
        len(historical)
    )

    cols[3].metric(
        "Forecast Months",
        months
    )

    st.subheader("Historical and Predicted Revenue")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=historical["month"],
        y=historical["revenue"],
        mode="lines+markers",
        name="Historical Revenue",
        line=dict(color="#3b82f6", width=3)
    ))

    fig.add_trace(go.Scatter(
        x=forecast["month"],
        y=forecast["predicted_revenue"],
        mode="lines+markers",
        name="Predicted Revenue",
        line=dict(
            color="#22c55e",
            width=3,
            dash="dash"
        )
    ))

    fig.update_layout(
        height=500,
        xaxis_title="Month",
        yaxis_title="Revenue",
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.subheader("Model Performance")

    left, right = st.columns(2)

    left.metric(
        "Mean Absolute Error",
        f"{metrics['MAE']:,.2f}"
    )

    right.metric(
        "R² Score",
        f"{metrics['R2']:.4f}"
    )

    st.caption(
        "Model performance is evaluated using the most recent 20% of historical months."
    )

    if metrics["R2"] < 0.5:

        st.warning(
            "The model has limited predictive performance. Use forecasts cautiously."
        )

    if (forecast["predicted_revenue"] < 0).any():

        st.warning(
            "The model predicts negative revenue in some months. Review these estimates before use."
        )

    st.divider()

    st.subheader("Monthly Revenue Forecast")

    display = forecast.copy()

    display["month"] = display["month"].dt.strftime("%B %Y")

    display["predicted_revenue"] = (
        display["predicted_revenue"].round(2)
    )

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download Revenue Forecast",
        data=forecast.to_csv(index=False),
        file_name="revenue_forecast.csv",
        mime="text/csv"
    )

    st.info(
        "Forecasts begin after the latest available historical month. Predictions are estimates, not guaranteed revenue."
    )