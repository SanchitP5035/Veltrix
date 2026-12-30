import streamlit as st
import plotly.express as px
from DynamicAnalytics import analyze_performance

def show_product_intelligence(df):

    st.subheader("Product Performance Intelligence")

    if "product_name" not in df.columns:
        st.warning("Product information is unavailable.")
        return

    filters = st.columns(3)

    fields = {
        "category": "Category",
        "sub_category": "Subcategory",
        "country": "Country"
    }

    for i, (column, label) in enumerate(fields.items()):

        if column in df.columns:

            options = sorted(
                df[column].dropna().unique().tolist()
            )

            selected = filters[i].multiselect(
                label,
                options,
                key=f"product_{column}"
            )

            if selected:
                df = df[df[column].isin(selected)]

    if df.empty:
        st.warning("No products match the selected filters.")
        return

    groups = ["product_name"]

    if "product_id" in df.columns:
        groups.insert(0, "product_id")

    products = analyze_performance(df, groups)

    products["product_label"] = products["product_name"].astype(str)

    if "product_id" in products.columns:
        products["product_label"] += (
            " (" + products["product_id"].astype(str) + ")"
        )

    cols = st.columns(4)

    cols[0].metric("Total Products", f"{len(products):,}")

    cols[1].metric(
        "Product Revenue",
        f"{products['revenue'].sum():,.2f}"
    )

    if "profit" in products.columns:

        cols[2].metric(
            "Profitable Products",
            int((products["profit"] > 0).sum())
        )

        cols[3].metric(
            "Loss-Making Products",
            int((products["profit"] < 0).sum())
        )

    st.divider()

    top_n = st.slider(
        "Number of Products to Display",
        5, 30, 10
    )

    top = products.nlargest(top_n, "revenue")

    fig = px.bar(
        top.sort_values("revenue"),
        x="revenue",
        y="product_label",
        orientation="h",
        color="revenue",
        title="Top Products by Revenue",
        color_continuous_scale="Blues"
    )

    fig.update_layout(height=550)

    st.plotly_chart(fig, use_container_width=True)

    if "profit" in products.columns:

        left, right = st.columns(2)

        profitable = products[
            products["profit"] > 0
        ].nlargest(top_n, "profit")

        if not profitable.empty:

            fig = px.bar(
                profitable.sort_values("profit"),
                x="profit",
                y="product_label",
                orientation="h",
                title="Most Profitable Products",
                color_discrete_sequence=["#22c55e"]
            )

            left.plotly_chart(fig, use_container_width=True)

        losses = products[
            products["profit"] < 0
        ].nsmallest(top_n, "profit")

        if not losses.empty:

            fig = px.bar(
                losses.sort_values("profit"),
                x="profit",
                y="product_label",
                orientation="h",
                title="Biggest Loss-Making Products",
                color_discrete_sequence=["#ef4444"]
            )

            right.plotly_chart(fig, use_container_width=True)

        st.subheader("Revenue vs Profit Analysis")

        fig = px.scatter(
            products,
            x="revenue",
            y="profit",
            hover_name="product_label",
            color="profit",
            color_continuous_scale="RdYlGn",
            color_continuous_midpoint=0,
            title="Product Profitability Distribution"
        )

        fig.add_hline(y=0, line_dash="dash")

        st.plotly_chart(fig, use_container_width=True)

    if "sub_category" in df.columns:

        st.subheader("Subcategory Performance")

        subcategory = analyze_performance(df, "sub_category")

        fig = px.bar(
            subcategory,
            x="sub_category",
            y="revenue",
            color="revenue",
            title="Revenue by Subcategory"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            subcategory.round(2),
            use_container_width=True
        )

    st.divider()

    st.subheader("Product Search")

    search = st.text_input(
        "Search by Product Name or ID"
    )

    if search:

        products = products[
            products["product_label"].str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )
        ]

    st.dataframe(
        products.drop(columns=["product_label"]).round(2),
        use_container_width=True
    )
