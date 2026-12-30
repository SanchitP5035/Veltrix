import streamlit as st
import plotly.express as px
from DynamicAnalytics import analyze_performance

def show_logistics_intelligence(df):

    st.subheader("Logistics and Shipping Intelligence")

    fields = ["ship_mode", "shipping_cost", "shipping_days", "order_priority"]

    if not any(col in df.columns for col in fields):

        st.info("Your dataset does not contain logistics information.")

        st.write(
            "To unlock Logistics Intelligence, include one or more "
            "of the following columns in your dataset:"
        )

        st.markdown("""
        - **Shipping Date** — Dispatch time analysis
        - **Shipping Method** — Shipping performance
        - **Shipping Cost** — Transportation expenses
        - **Order Priority** — Order urgency analysis
        """)

        st.caption(
            "These fields are optional. You can continue using "
            "all other available analytics modules."
        )

        return

    filters = st.columns(3)

    fields = {
        "country": "Country",
        "year": "Year",
        "ship_mode": "Shipping Method"
    }

    for i, (column, label) in enumerate(fields.items()):

        if column in df.columns:

            options = sorted(
                df[column].dropna().unique().tolist()
            )

            selected = filters[i].multiselect(
                label,
                options,
                key=f"logistics_{column}"
            )

            if selected:
                df = df[df[column].isin(selected)]

    if df.empty:
        st.warning("No records match the selected filters.")
        return

    cols = st.columns(4)

    if "shipping_cost" in df.columns:

        cost = df["shipping_cost"].sum()
        revenue = df["sales"].sum()

        cols[0].metric(
            "Total Shipping Cost",
            f"{cost:,.2f}"
        )

        cols[1].metric(
            "Shipping Cost / Revenue",
            f"{cost / revenue * 100:.2f}%" if revenue > 0 else "N/A"
        )

        if "order_id" in df.columns:

            orders = df["order_id"].nunique()

            cols[2].metric(
                "Shipping Cost per Order",
                f"{cost / orders:,.2f}" if orders else "N/A"
            )

    if "shipping_days" in df.columns:

        cols[3].metric(
            "Average Dispatch Days",
            f"{df['shipping_days'].mean():.2f}"
        )

    st.divider()

    if "ship_mode" in df.columns:

        st.subheader("Shipping Method Performance")

        shipping = analyze_performance(df, "ship_mode")

        if "shipping_cost" in shipping.columns:

            fig = px.bar(
                shipping,
                x="ship_mode",
                y="shipping_cost",
                color="shipping_cost",
                title="Total Cost by Shipping Method",
                color_continuous_scale="Blues"
            )

            st.plotly_chart(fig, use_container_width=True)

            if "orders" in shipping.columns:

                shipping["cost_per_order"] = (
                    shipping["shipping_cost"]
                    / shipping["orders"].replace(0, float("nan"))
                )

                fig = px.bar(
                    shipping,
                    x="ship_mode",
                    y="cost_per_order",
                    color="cost_per_order",
                    title="Shipping Cost per Order"
                )

                st.plotly_chart(fig, use_container_width=True)

        if "average_dispatch_days" in shipping.columns:

            fig = px.bar(
                shipping,
                x="ship_mode",
                y="average_dispatch_days",
                color="ship_mode",
                title="Average Dispatch Time by Shipping Method"
            )

            fig.update_layout(showlegend=False)

            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            shipping.round(2),
            use_container_width=True
        )

    if "shipping_days" in df.columns:

        st.divider()

        st.subheader("Dispatch Time Distribution")

        fig = px.histogram(
            df,
            x="shipping_days",
            title="Distribution of Dispatch Days"
        )

        st.plotly_chart(fig, use_container_width=True)

    if "order_priority" in df.columns:

        st.divider()

        st.subheader("Order Priority Analysis")

        priority = analyze_performance(df, "order_priority")

        if "average_dispatch_days" in priority.columns:

            fig = px.bar(
                priority,
                x="order_priority",
                y="average_dispatch_days",
                color="order_priority",
                title="Dispatch Time by Order Priority"
            )

            st.plotly_chart(fig, use_container_width=True)

        if "shipping_cost" in priority.columns:

            fig = px.bar(
                priority,
                x="order_priority",
                y="shipping_cost",
                color="shipping_cost",
                title="Shipping Expenses by Order Priority"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            priority.round(2),
            use_container_width=True
        )

    st.caption(
        "Dispatch time measures order date to shipping date, not delivery time. Average dispatch time is calculated across individual records."
    )