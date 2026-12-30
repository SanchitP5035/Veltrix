import streamlit as st
import pandas as pd
from BusinessInsights import generate_insights

def show_business_insights(df):

    st.subheader("Automated Business Intelligence")

    st.write(
        "Discover business risks, opportunities and recommended actions."
    )

    filters = st.columns(3)

    fields = {
        "year": "Year",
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
                key=f"insights_{column}"
            )

            if selected:
                df = df[df[column].isin(selected)]

    if df.empty:
        st.warning("No records match the selected filters.")
        return

    insights = generate_insights(df)

    if not insights:
        st.info("Insufficient information to generate insights.")
        return

    warnings = [
        item for item in insights
        if item["type"] == "Warning"
    ]

    opportunities = [
        item for item in insights
        if item["type"] == "Opportunity"
    ]

    performance = [
        item for item in insights
        if item["type"] == "Performance"
    ]

    cols = st.columns(4)

    cols[0].metric("Total Insights", len(insights))
    cols[1].metric("Risk Warnings", len(warnings))
    cols[2].metric("Opportunities", len(opportunities))
    cols[3].metric("Performance Insights", len(performance))

    st.divider()

    selected_type = st.radio(
        "Filter Insights",
        ["All", "Warning", "Opportunity", "Performance"],
        horizontal=True
    )

    ordered_insights = warnings + opportunities + performance

    for insight in ordered_insights:

        if selected_type != "All" and insight["type"] != selected_type:
            continue

        with st.container(border=True):

            if insight["type"] == "Warning":
                st.error(insight["title"])

            elif insight["type"] == "Opportunity":
                st.success(insight["title"])

            else:
                st.info(insight["title"])

            st.write(insight["message"])

            st.markdown("**Recommended Action**")

            st.write(insight["recommendation"])

    st.divider()

    st.subheader("Export Business Insights")

    report = pd.DataFrame(insights)

    st.download_button(
        label="Download Business Insights",
        data=report.to_csv(index=False),
        file_name="business_insights.csv",
        mime="text/csv"
    )

    st.caption(
        "Insights are generated using rule-based business analytics. "
        "Recommendations should be reviewed before making business decisions."
    )