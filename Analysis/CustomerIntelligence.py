import streamlit as st
import plotly.express as px
from DynamicAnalytics import analyze_performance

def show_customer_intelligence(df):

    st.subheader("Customer Performance Intelligence")

    if "customer_id" not in df.columns and "customer_name" not in df.columns:
        st.warning("Customer information is unavailable.")
        return

    filters = st.columns(3)

    fields = {
        "segment": "Customer Segment",
        "country": "Country",
        "year": "Year"
    }

    for i, (column, label) in enumerate(fields.items()):

        if column in df.columns:

            options = sorted(
                df[column].dropna().unique().tolist()
            )

            selected = filters[i].multiselect(
                label,
                options,
                key=f"customer_{column}"
            )

            if selected:
                df = df[df[column].isin(selected)]

    if df.empty:
        st.warning("No customers match the selected filters.")
        return

    if "customer_id" in df.columns:
        groups = ["customer_id"]
    else:
        groups = ["customer_name"]

    customers = analyze_performance(df, groups)

    customers["customer_label"] = customers[groups[0]].astype(str)

    if "customer_id" in df.columns and "customer_name" in df.columns:

        names = df.groupby("customer_id")["customer_name"].first()

        customers["customer_name"] = customers["customer_id"].map(names)

        customers["customer_label"] = (
            customers["customer_name"].fillna("Unknown").astype(str)
            + " (" + customers["customer_id"].astype(str) + ")"
        )

    cols = st.columns(4)

    cols[0].metric(
        "Total Customers",
        f"{len(customers):,}"
    )

    cols[1].metric(
        "Revenue per Customer",
        f"{customers['revenue'].mean():,.2f}"
    )

    if "orders" in customers.columns:

        repeat = int((customers["orders"] > 1).sum())

        cols[2].metric(
            "Repeat Customers",
            f"{repeat:,}"
        )

    if "profit" in customers.columns:

        cols[3].metric(
            "Loss-Making Customers",
            int((customers["profit"] < 0).sum())
        )

    if "customer_id" not in df.columns:
        st.caption("Customer counts are estimated using customer names.")

    st.divider()

    top_n = st.slider(
        "Number of Customers to Display",
        5, 30, 10
    )

    top = customers.nlargest(top_n, "revenue")

    fig = px.bar(
        top.sort_values("revenue"),
        x="revenue",
        y="customer_label",
        orientation="h",
        color="revenue",
        title="Top Customers by Revenue",
        color_continuous_scale="Blues"
    )

    fig.update_layout(height=500)

    st.plotly_chart(fig, use_container_width=True)

    if "profit" in customers.columns:

        left, right = st.columns(2)

        profitable = customers[
            customers["profit"] > 0
        ].nlargest(top_n, "profit")

        if not profitable.empty:

            fig = px.bar(
                profitable.sort_values("profit"),
                x="profit",
                y="customer_label",
                orientation="h",
                title="Most Profitable Customers",
                color_discrete_sequence=["#22c55e"]
            )

            left.plotly_chart(fig, use_container_width=True)

        losses = customers[
            customers["profit"] < 0
        ].nsmallest(top_n, "profit")

        if not losses.empty:

            fig = px.bar(
                losses.sort_values("profit"),
                x="profit",
                y="customer_label",
                orientation="h",
                title="Loss-Making Customers",
                color_discrete_sequence=["#ef4444"]
            )

            right.plotly_chart(fig, use_container_width=True)

    if "orders" in customers.columns:

        st.subheader("Customer Loyalty Analysis")

        repeat = int((customers["orders"] > 1).sum())
        single = int((customers["orders"] == 1).sum())

        fig = px.pie(
            names=["Repeat Customers", "One-Time Customers"],
            values=[repeat, single],
            hole=0.5,
            title="Customer Purchase Frequency"
        )

        st.plotly_chart(fig, use_container_width=True)

        repeat_rate = repeat / len(customers) * 100

        st.metric(
            "Repeat Customer Rate",
            f"{repeat_rate:.2f}%"
        )

    if "segment" in df.columns:

        st.subheader("Customer Segment Performance")

        segment = analyze_performance(df, "segment")

        metrics = ["revenue"]

        if "profit" in segment.columns:
            metrics.append("profit")

        fig = px.bar(
            segment,
            x="segment",
            y=metrics,
            barmode="group",
            title="Revenue and Profit by Customer Segment"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            segment.round(2),
            use_container_width=True
        )

    st.divider()

    st.subheader("Customer Search")

    search = st.text_input(
        "Search by Customer Name or ID"
    )

    if search:

        customers = customers[
            customers["customer_label"].str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )
        ]

    st.dataframe(
        customers.drop(columns=["customer_label"]).round(2),
        use_container_width=True
    )