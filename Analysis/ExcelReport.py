from io import BytesIO
import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from DynamicKPIs import calculate_dynamic_kpis
from DynamicAnalytics import analyze_performance
from BusinessInsights import generate_insights
from SalesForecasting import forecast_sales

def generate_excel_report(df):

    buffer = BytesIO()

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:

        def write_sheet(data, name):

            data = data.copy()

            for column in data.select_dtypes(
                include=["object", "string"]
            ).columns:

                data[column] = data[column].map(
                    lambda value: "'" + value
                    if isinstance(value, str)
                    and value.lstrip().startswith(
                        ("=", "+", "-", "@")
                    )
                    else value
                )

            data.to_excel(
                writer,
                sheet_name=name,
                index=False
            )

        kpis = calculate_dynamic_kpis(df)

        summary = pd.DataFrame(
            list(kpis.items()),
            columns=["Business Metric", "Value"]
        )

        write_sheet(summary, "Executive Summary")

        sections = [

            ("Annual Performance", "year"),

            ("Monthly Performance", "year_month"),

            ("Country Performance", "country"),

            ("State Performance", ["country", "state"]),

            ("City Performance", ["country", "state", "city"]),

            ("Market Performance", "market"),

            ("Category Performance", "category"),

            ("Subcategory Performance", "sub_category"),

            ("Product Performance", "product_name"),

            ("Customer Performance", "customer_id"),

            ("Customer Segments", "segment"),

            ("Shipping Performance", "ship_mode"),

            ("Order Priority", "order_priority"),

            ("Discount Analysis", "discount")

        ]

        for sheet_name, columns in sections:

            result = analyze_performance(df, columns)

            if result is not None and not result.empty:

                if sheet_name == "Annual Performance":
                    result = result.sort_values("year")

                elif sheet_name == "Monthly Performance":
                    result = result.sort_values("year_month")

                write_sheet(
                    result.round(2),
                    sheet_name
                )

        insights = generate_insights(df)

        if insights:

            write_sheet(
                pd.DataFrame(insights),
                "Business Insights"
            )

        historical, forecast, metrics, error = forecast_sales(
            df, months=6
        )

        if not error:

            write_sheet(
                forecast.round({"predicted_revenue": 2}),
                "Revenue Forecast"
            )

            model_performance = pd.DataFrame({

                "Metric": [
                    "Mean Absolute Error",
                    "R2 Score",
                    "Historical Months"
                ],

                "Value": [
                    metrics["MAE"],
                    metrics["R2"],
                    len(historical)
                ]

            })

            write_sheet(
                model_performance,
                "Model Performance"
            )

        else:

            write_sheet(
                pd.DataFrame({"Forecast Status": [error]}),
                "Revenue Forecast"
            )

        notes = pd.DataFrame({

            "Report Notes": [

                "Monetary values use the source dataset units.",

                "Forecasts are estimates, not guaranteed revenue.",

                "Forecast accuracy should be reviewed before use.",

                "Business recommendations are rule-based.",

                "Dispatch days measure order date to shipping date.",

                "Distinct order counts may overlap across groups."

            ]

        })

        write_sheet(notes, "Report Notes")

        if len(df) <= 1048575:

            write_sheet(df, "Business Data")

        else:

            write_sheet(
                pd.DataFrame({
                    "Status": [
                        "Business data exceeds the Excel worksheet row limit."
                    ]
                }),
                "Business Data"
            )

        workbook = writer.book

        for sheet in workbook.worksheets:

            sheet.freeze_panes = "A2"

            sheet.auto_filter.ref = sheet.dimensions

            sheet.sheet_view.showGridLines = False

            for cell in sheet[1]:

                cell.fill = PatternFill(
                    fill_type="solid",
                    fgColor="14213D"
                )

                cell.font = Font(
                    color="FFFFFF",
                    bold=True,
                    size=11
                )

                cell.alignment = Alignment(
                    horizontal="center",
                    vertical="center"
                )

            sheet.row_dimensions[1].height = 28

            for column_cells in sheet.iter_cols(
                max_row=min(sheet.max_row, 200)
            ):

                max_length = 0

                column_letter = get_column_letter(
                    column_cells[0].column
                )

                for cell in column_cells:

                    if cell.value is not None:

                        max_length = max(
                            max_length,
                            len(str(cell.value))
                        )

                sheet.column_dimensions[
                    column_letter
                ].width = min(max(max_length + 4, 16), 65)

    buffer.seek(0)

    return buffer.getvalue()