import streamlit as st
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "Analysis"))

from DataImport import import_data
from ColumnMapping import detect_columns
from DynamicValidation import validate_data
from FeatureEngineering import engineer_features
from ExecutiveDashboard import show_dashboard
from GeographicalIntelligence import show_geographical_intelligence
from ProductIntelligence import show_product_intelligence
from CustomerIntelligence import show_customer_intelligence
from SalesAnalyticsDashboard import show_sales_analytics
from LogisticsIntelligence import show_logistics_intelligence
from ForecastingDashboard import show_sales_forecasting
from InsightsDashboard import show_business_insights
from ReportsDashboard import show_reports

st.set_page_config(
    page_title="Sales & Revenue Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "business_data" not in st.session_state:
    st.session_state.business_data = None

if "dataset_name" not in st.session_state:
    st.session_state.dataset_name = None

st.sidebar.title("Sales Intelligence")

page = st.sidebar.radio(
    "WORKSPACE",
    [
        "Executive Dashboard",
        "Import Business Data",
        "Sales Analytics",
        "Geographical Intelligence",
        "Product Intelligence",
        "Customer Intelligence",
        "Logistics Intelligence",
        "Sales Forecasting",
        "Smart Business Insights",
        "Reports"
    ]
)

st.sidebar.divider()

if st.session_state.business_data is not None:
    st.sidebar.success("Dataset Connected")
    st.sidebar.caption(st.session_state.dataset_name)

    if st.sidebar.button("Clear Dataset"):
        st.session_state.business_data = None
        st.session_state.dataset_name = None
        st.rerun()

else:
    st.sidebar.warning("No Dataset Connected")

st.sidebar.divider()
st.sidebar.caption("Sales & Revenue Intelligence")
st.sidebar.caption("Version 1.0 — Prototype")

st.title(page)

if page == "Executive Dashboard":

    st.subheader("Welcome to Sales & Revenue Intelligence")

    st.write(
        "Transform your business data into actionable insights."
    )

    if st.session_state.business_data is None:

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Revenue", "—")
        col2.metric("Total Profit", "—")
        col3.metric("Total Orders", "—")
        col4.metric("Profit Margin", "—")

        st.info("Import your business data to begin analysis.")

    else:
        show_dashboard(st.session_state.business_data)

elif page == "Import Business Data":

    st.subheader("Connect Your Business Dataset")

    st.write(
        "Upload your company's sales records or explore our global demo dataset."
    )

    st.warning(
        "This is a prototype. Use sample or non-confidential business data only."
    )

    source = st.radio(
        "Select Data Source",
        ["Upload Company Data", "Global Superstore Demo"],
        horizontal=True
    )

    selected_file = None
    dataset_name = None

    if source == "Upload Company Data":

        uploaded_file = st.file_uploader(
            "Upload Sales Dataset",
            type=["csv", "xlsx", "xls"]
        )

        if uploaded_file is not None:
            selected_file = uploaded_file
            dataset_name = uploaded_file.name

    else:
        selected_file = BASE_DIR / "Dataset" / "global_sales_data.csv"
        dataset_name = "Global Superstore Demo"

        st.info(
            "Explore 51,290 historical sales records across 147 countries and territories."
        )

    if selected_file is not None:

        try:
            raw_df = import_data(selected_file)

            col1, col2 = st.columns(2)

            col1.metric("Total Records", f"{len(raw_df):,}")
            col2.metric("Total Columns", len(raw_df.columns))

            st.subheader("Dataset Preview")

            st.dataframe(
                raw_df.head(10),
                use_container_width=True
            )

            detected_mapping = detect_columns(raw_df)
            mapping = {}

            st.subheader("Column Mapping")

            st.write(
                "Review and confirm the detected business fields."
            )

            options = ["Not Available"] + raw_df.columns.tolist()

            for target in detected_mapping.keys() | {"sales", "order_date"}:

                detected = detected_mapping.get(
                    target, "Not Available"
                )

                selected = st.selectbox(
                    target.replace("_", " ").title(),
                    options,
                    index=options.index(detected),
                    key=f"mapping_{dataset_name}_{target}"
                )

                if selected != "Not Available":
                    mapping[target] = selected

            if st.button("Validate and Connect Dataset", type="primary"):

                if len(set(mapping.values())) != len(mapping):

                    st.error(
                        "A source column cannot be mapped to multiple fields."
                    )

                else:

                    with st.spinner("Processing business data..."):

                        validated_df, errors, warnings = validate_data(
                            raw_df, mapping
                        )

                        for warning in warnings:
                            st.warning(warning)

                        if errors:

                            for error in errors:
                                st.error(error)

                        else:

                            processed_df = engineer_features(
                                validated_df
                            )

                            st.session_state.business_data = processed_df
                            st.session_state.dataset_name = dataset_name

                            st.rerun()

        except Exception as error:
            st.error(f"Unable to process dataset: {error}")

elif page == "Geographical Intelligence":

    if st.session_state.business_data is None:
        st.warning("Connect a business dataset first.")

    else:
        show_geographical_intelligence(
            st.session_state.business_data
        )

elif page == "Product Intelligence":

    if st.session_state.business_data is None:
        st.warning("Connect a business dataset first.")

    else:
        show_product_intelligence(
            st.session_state.business_data
        )
elif page == "Customer Intelligence":

    if st.session_state.business_data is None:
        st.warning("Connect a business dataset first.")

    else:
        show_customer_intelligence(
            st.session_state.business_data
        )

elif page == "Sales Analytics":

    if st.session_state.business_data is None:
        st.warning("Connect a business dataset first.")

    else:
        show_sales_analytics(
            st.session_state.business_data
        )

elif page == "Logistics Intelligence":

    if st.session_state.business_data is None:
        st.warning("Connect a business dataset first.")

    else:
        show_logistics_intelligence(
            st.session_state.business_data
        )

elif page == "Sales Forecasting":

    if st.session_state.business_data is None:
        st.warning("Connect a business dataset first.")

    else:
        show_sales_forecasting(
            st.session_state.business_data
        )

elif page == "Smart Business Insights":

    if st.session_state.business_data is None:
        st.warning("Connect a business dataset first.")

    else:
        show_business_insights(
            st.session_state.business_data
        )

elif page == "Reports":

    if st.session_state.business_data is None:
        st.warning("Connect a business dataset first.")

    else:
        show_reports(
            st.session_state.business_data,
            st.session_state.dataset_name
        )
        
else:

    if st.session_state.business_data is None:
        st.warning("Connect a business dataset first.")

    else:
        st.info("This module is under development.")