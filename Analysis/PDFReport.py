from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from DynamicKPIs import calculate_dynamic_kpis
from DynamicAnalytics import analyze_performance
from BusinessInsights import generate_insights
from SalesForecasting import forecast_sales

def generate_pdf_report(df, dataset_name="Business Dataset"):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    elements = []

    def heading(text):

        elements.append(
            Paragraph(escape(text), styles["Heading2"])
        )

        elements.append(Spacer(1, 10))

    def paragraph(text):

        elements.append(
            Paragraph(escape(str(text)), styles["Normal"])
        )

        elements.append(Spacer(1, 8))

    def format_value(value):

        if value is None:
            return "N/A"

        if isinstance(value, int):
            return f"{value:,}"

        if isinstance(value, float):
            return f"{value:,.2f}"

        return str(value)

    def add_table(data, widths):

        table = Table(
            data,
            colWidths=widths,
            repeatRows=1
        )

        table.setStyle(TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#14213D")),

            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.white),

            ("FONTNAME", (0, 0), (-1, 0),
             "Helvetica-Bold"),

            ("FONTSIZE", (0, 0), (-1, -1), 9),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),

            ("TOPPADDING", (0, 0), (-1, -1), 9),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F1F5F9")]),

            ("GRID", (0, 0), (-1, -1),
             0.4, colors.HexColor("#CBD5E1")),

            ("VALIGN", (0, 0), (-1, -1), "TOP")

        ]))

        elements.append(table)
        elements.append(Spacer(1, 18))

    elements.append(
        Paragraph(
            "Sales &amp; Revenue Intelligence",
            styles["Title"]
        )
    )

    elements.append(
        Paragraph(
            "Business Performance Report",
            styles["Heading2"]
        )
    )

    paragraph(f"Dataset: {dataset_name}")

    paragraph(
        f"Generated on: {datetime.now().strftime('%d %B %Y')}"
    )

    paragraph(f"Total records analyzed: {len(df):,}")

    paragraph(
        f"Reporting period: "
        f"{df['order_date'].min():%d %b %Y} to "
        f"{df['order_date'].max():%d %b %Y}"
    )

    heading("1. Executive Summary")

    kpis = calculate_dynamic_kpis(df)

    kpi_data = [["Business Metric", "Value"]]

    for name, value in kpis.items():

        kpi_data.append([
            name,
            format_value(value)
        ])

    add_table(kpi_data, [300, 210])

    sections = [

        ("2. Country Performance", "country"),

        ("3. Category Performance", "category"),

        ("4. Product Performance", "product_name"),

        ("5. Customer Segment Performance", "segment"),

        ("6. Shipping Performance", "ship_mode")

    ]

    for title, column in sections:

        if column not in df.columns:
            continue

        result = analyze_performance(df, column)

        if result is None or result.empty:
            continue

        heading(title)

        result = result.head(10)

        has_profit = "profit" in result.columns

        headers = ["Name", "Revenue"]

        if has_profit:
            headers.append("Profit")

        data = [headers]

        for _, row in result.iterrows():

            record = [

                Paragraph(
                    escape(str(row[column])),
                    styles["Normal"]
                ),

                format_value(row["revenue"])

            ]

            if has_profit:
                record.append(
                    format_value(row["profit"])
                )

            data.append(record)

        widths = [270, 120, 120] if has_profit else [330, 180]

        add_table(data, widths)

    heading("7. Smart Business Insights")

    insights = generate_insights(df)

    if not insights:
        paragraph("No insights are available.")

    for insight in insights:

        elements.append(
            Paragraph(
                escape(
                    f"{insight['type']}: {insight['title']}"
                ),
                styles["Heading3"]
            )
        )

        paragraph(insight["message"])

        paragraph(
            f"Recommendation: {insight['recommendation']}"
        )

    heading("8. Revenue Forecast")

    historical, forecast, metrics, error = forecast_sales(
        df, months=6
    )

    if error:

        paragraph(error)

    else:

        paragraph(
            f"Predicted six-month revenue: "
            f"{forecast['predicted_revenue'].sum():,.2f}"
        )

        paragraph(
            f"Mean Absolute Error: {metrics['MAE']:,.2f}"
        )

        paragraph(
            f"R2 Score: {metrics['R2']:.4f}"
        )

        forecast_data = [
            ["Month", "Predicted Revenue"]
        ]

        for _, row in forecast.iterrows():

            forecast_data.append([

                row["month"].strftime("%B %Y"),

                format_value(row["predicted_revenue"])

            ])

        add_table(forecast_data, [300, 210])

        if metrics["R2"] < 0.5:

            paragraph(
                "Warning: The forecasting model has limited predictive performance."
            )

        paragraph(
            "Forecasts are estimates based on historical patterns and are not guaranteed."
        )

    heading("9. Report Information")

    paragraph(
        "This report was automatically generated by Sales & Revenue Intelligence."
    )

    paragraph(
        "Monetary values use the units supplied in the source dataset. "
        "Recommendations and predictions should be reviewed before making business decisions."
    )

    def footer(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(
            colors.HexColor("#64748B")
        )

        canvas.drawString(
            40, 20,
            "Sales & Revenue Intelligence"
        )

        canvas.drawRightString(
            A4[0] - 40, 20,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        elements,
        onFirstPage=footer,
        onLaterPages=footer
    )

    buffer.seek(0)

    return buffer.getvalue()