import streamlit as st
from PDFReport import generate_pdf_report
from ExcelReport import generate_excel_report

def show_reports(df, dataset_name):

    st.subheader("Business Report Center")

    st.write(
        "Generate and download professional business performance reports."
    )

    filters = st.columns(3)

    fields = {
        "year": "Reporting Year",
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
                key=f"reports_{column}"
            )

            if selected:
                df = df[df[column].isin(selected)]

    if df.empty:
        st.warning("No records match the selected filters.")
        return

    st.divider()

    st.subheader("Report Overview")

    cols = st.columns(3)

    cols[0].metric(
        "Records Included",
        f"{len(df):,}"
    )

    cols[1].metric(
        "Total Revenue",
        f"{df['sales'].sum():,.2f}"
    )

    if "profit" in df.columns:

        cols[2].metric(
            "Total Profit",
            f"{df['profit'].sum():,.2f}"
        )

    st.caption(
        f"Reporting Period: "
        f"{df['order_date'].min():%d %b %Y} to "
        f"{df['order_date'].max():%d %b %Y}"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader("PDF Business Report")

            st.write(
                "A professional management report containing "
                "executive summaries, performance analysis, "
                "business recommendations and revenue forecasts."
            )

            if st.button(
                "Generate PDF Report",
                key="generate_pdf",
                use_container_width=True
            ):

                try:

                    with st.spinner("Generating PDF report..."):

                        pdf = generate_pdf_report(
                            df, dataset_name
                        )

                    st.success("PDF report generated successfully.")

                    st.download_button(
                        label="Download PDF Report",
                        data=pdf,
                        file_name="Business_Performance_Report.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )

                except Exception as error:

                    st.error(f"PDF generation failed: {error}")

    with right:

        with st.container(border=True):

            st.subheader("Excel Business Report")

            st.write(
                "A detailed analytical workbook containing "
                "business metrics, performance worksheets, "
                "forecasts and processed business records."
            )

            if st.button(
                "Generate Excel Report",
                key="generate_excel",
                use_container_width=True
            ):

                try:

                    with st.spinner("Generating Excel workbook..."):

                        excel = generate_excel_report(df)

                    st.success("Excel report generated successfully.")

                    st.download_button(
                        label="Download Excel Report",
                        data=excel,
                        file_name="Business_Performance_Report.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )

                except Exception as error:

                    st.error(f"Excel generation failed: {error}")

    st.divider()

    st.info(
        "Reports are generated using the selected filters. "
        "Forecasting requires at least 24 consecutive months of sales history."
    )

    st.caption(
        "Excel reports include processed business records. "
        "Review report contents before sharing them."
    )