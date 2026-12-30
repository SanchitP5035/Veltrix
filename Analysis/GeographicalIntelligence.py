import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import json
from pathlib import Path
from DynamicAnalytics import analyze_performance

BASE_DIR = Path(__file__).resolve().parent.parent


@st.cache_data
def load_world_map():
    with open(
        BASE_DIR / "Dataset" / "optimized_world_map.geojson",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def show_geographical_intelligence(df):

    st.subheader("Global Business Performance")

    if "country" not in df.columns:
        st.warning("Country information is unavailable in this dataset.")
        return

    country = analyze_performance(df, "country")

    if country.empty:
        st.warning("No geographical records are available.")
        return

    metrics = {
        "Revenue": "revenue"
    }

    if "profit" in country.columns:
        metrics["Profit"] = "profit"
        metrics["Profit Margin"] = "profit_margin"

    if "orders" in country.columns:
        metrics["Orders"] = "orders"

    selected_metric = st.selectbox(
        "Map Performance Metric",
        list(metrics.keys())
    )

    metric = metrics[selected_metric]

    cols = st.columns(3)

    cols[0].metric(
        "Countries Covered",
        df["country"].nunique()
    )

    cols[1].metric(
        "Leading Revenue Market",
        country.iloc[0]["country"]
    )

    if "profit" in country.columns:
        cols[2].metric(
            "Loss-Making Countries",
            int((country["profit"] < 0).sum())
        )

    map_options = {
        "color_continuous_scale": "Blues"
    }

    if metric in ["profit", "profit_margin"]:
        map_options = {
            "color_continuous_scale": "RdYlGn",
            "color_continuous_midpoint": 0
        }

    world_map = load_world_map()

    world_names = [
        feature["properties"]["country"]
        for feature in world_map["features"]
    ]

    country_aliases = {
        "United States": "United States of America",
        "Czech Republic": "Czechia",
        "Democratic Republic of Congo":
            "Democratic Republic of the Congo",
        "Congo": "Republic of the Congo",
        "United Republic of Tanzania": "Tanzania",
        "Russian Federation": "Russia",
        "Viet Nam": "Vietnam",
        "Ivory Coast": "Ivory Coast",
        "Myanmar (Burma)": "Myanmar",
        "Swaziland": "Eswatini",
        "Turkey": "Turkey"
    }

    name_lookup = {
        name.strip().casefold(): name
        for name in world_names
    }

    def match_country(name):
        name = str(name).strip()

        if name.casefold() in name_lookup:
            return name_lookup[name.casefold()]

        alias = country_aliases.get(name, name)

        return name_lookup.get(
            alias.casefold(),
            alias
        )

    country["map_country"] = country["country"].apply(
        match_country
    )

    fig = px.choropleth(
        country,
        geojson=world_map,
        locations="map_country",
        featureidkey="properties.country",
        color=metric,
        hover_name="country",
        hover_data=[
            col for col in ["revenue", "profit", "orders"]
            if col in country.columns
        ],
        projection="natural earth",
        title=f"Global {selected_metric} Distribution",
        **map_options
    )

    background = go.Choropleth(
        geojson=world_map,
        locations=world_names,
        featureidkey="properties.country",
        z=[0] * len(world_names),
        colorscale=[
            [0, "#d1d5db"],
            [1, "#d1d5db"]
        ],
        showscale=False,
        hoverinfo="skip",
        marker_line_color="#64748b",
        marker_line_width=0.4
    )

    fig.add_trace(background)

    fig.data = (
        fig.data[-1],
        *fig.data[:-1]
    )

    fig.update_geos(
        visible=False,
        showcoastlines=False,
        showcountries=False,
        showland=False,
        showframe=False,
        bgcolor="rgba(0,0,0,0)"
    )

    fig.update_layout(
        height=550,
        margin=dict(l=0, r=0, t=50, b=0),
        paper_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Map uses India's official territorial representation. "
        "Other boundaries are based on Natural Earth. "
        "Grey areas have no matched performance data."
    )

    unmatched = country[
        ~country["map_country"].isin(world_names)
    ]

    if not unmatched.empty:

        with st.expander(
            f"Unmatched Map Locations ({len(unmatched)})"
        ):
            st.write(
                "These locations remain included in all "
                "performance calculations and tables."
            )

            st.dataframe(
                unmatched[
                    ["country", "revenue"]
                ].round(2),
                use_container_width=True
            )

    country = country.drop(columns=["map_country"])

    st.divider()

    st.subheader("Country Performance")

    left, right = st.columns(2)

    top = country.nlargest(10, metric)

    fig = px.bar(
        top.sort_values(metric),
        x=metric,
        y="country",
        orientation="h",
        color=metric,
        title=f"Top 10 Countries by {selected_metric}",
        **map_options
    )

    left.plotly_chart(
        fig,
        use_container_width=True
    )

    if "profit" in country.columns:

        losses = country[country["profit"] < 0]
        losses = losses.nsmallest(10, "profit")

        if not losses.empty:

            fig = px.bar(
                losses.sort_values("profit"),
                x="profit",
                y="country",
                orientation="h",
                color_discrete_sequence=["#ef4444"],
                title="Top 10 Loss-Making Countries"
            )

            right.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            right.success(
                "No loss-making countries detected."
            )

    st.dataframe(
        country.round(2),
        use_container_width=True
    )

    st.divider()

    st.subheader("Geographical Drill-Down")

    countries = sorted(
        df["country"].dropna().unique().tolist()
    )

    if not countries:
        st.warning("No country information available.")
        return

    selected_country = st.selectbox(
        "Select Country",
        countries
    )

    country_df = df[
        df["country"] == selected_country
    ]

    st.metric(
        f"{selected_country} Revenue",
        f"{country_df['sales'].sum():,.2f}"
    )

    if "state" in country_df.columns:

        state = analyze_performance(
            country_df,
            "state"
        )

        fig = px.bar(
            state.head(15).sort_values("revenue"),
            x="revenue",
            y="state",
            orientation="h",
            color="revenue",
            title=f"Top States or Provinces in {selected_country}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            state.round(2),
            use_container_width=True
        )

        states = sorted(
            country_df["state"].dropna().unique().tolist()
        )

        selected_states = st.multiselect(
            "Filter States or Provinces",
            states
        )

        if selected_states:

            country_df = country_df[
                country_df["state"].isin(selected_states)
            ]

    if "city" in country_df.columns:

        groups = ["city"]

        if "state" in country_df.columns:
            groups = ["state", "city"]

        city = analyze_performance(
            country_df,
            groups
        )

        city["location"] = city["city"].astype(str)

        if "state" in city.columns:

            city["location"] = (
                city["city"].astype(str)
                + ", "
                + city["state"].astype(str)
            )

        fig = px.bar(
            city.head(15).sort_values("revenue"),
            x="revenue",
            y="location",
            orientation="h",
            color="revenue",
            title="Top 15 Cities by Revenue"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            city.round(2),
            use_container_width=True
        )