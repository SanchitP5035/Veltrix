from io import BytesIO
from xml.sax.saxutils import escape
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from .engine import kpis, group_tables, insights, forecast

def report_content(df):
    tables=group_tables(df)
    return tables, insights(df,tables), forecast(df,6)

def display(value):
    if value is None or pd.isna(value):
        return "N/A"
    if isinstance(value, (int,float)):
        return f"{value:,.2f}" if isinstance(value,float) else f"{value:,}"
    return str(value)

def excel_report(df,name,currency):
    buf=BytesIO()
    tables, advice, prediction=report_content(df)
    def safe(v):
        if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")):
            return "'"+v
        return v
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        def write(table,sheet):
            table=table.copy()
            for c in table.select_dtypes(include=["object","string"]).columns:
                table[c]=table[c].map(safe)
            table.columns=[safe(str(c)) for c in table.columns]
            table.to_excel(writer,sheet_name=sheet,index=False)
        write(pd.DataFrame(list(kpis(df).items()),columns=["Metric","Value"]),"Executive Summary")
        for key,table in tables.items():
            if not table.empty:
                if key in ("annual","monthly","discounts","dispatch"):
                    table=table.sort_values(table.columns[0])
                write(table,key.title())
        if advice:
            write(pd.DataFrame(advice),"Business Insights")
        if prediction["error"]:
            write(pd.DataFrame({"Status":[prediction["error"]]}),"Forecast")
        else:
            write(pd.DataFrame(prediction["forecast"]),"Forecast")
            write(pd.DataFrame(list(prediction["metrics"].items()),columns=["Metric","Value"]),"Model Performance")
        write(pd.DataFrame({"Report notes":[f"Dataset: {name}",f"Currency: {currency or 'Source units'}",
            "Forecasts are estimates, not guaranteed revenue. Review holdout performance and incomplete months.",
            "Recommendations are rule-based. Dispatch means order to shipping date.",
            "The report includes processed records; handle business information appropriately."]}),"Report Notes")
        write(df,"Business Data")
        for sheet in writer.book.worksheets:
            sheet.freeze_panes="A2"
            sheet.auto_filter.ref=sheet.dimensions
            for cell in sheet[1]:
                cell.fill=PatternFill("solid",fgColor="14213D")
                cell.font=Font(bold=True,color="FFFFFF")
            for cells in sheet.iter_cols(max_row=min(sheet.max_row,100)):
                width=max(len(str(c.value or "")) for c in cells)
                sheet.column_dimensions[get_column_letter(cells[0].column)].width=min(60,max(16,width+3))
    return buf.getvalue()

def pdf_report(df,name,currency):
    buf=BytesIO()
    styles=getSampleStyleSheet()
    document=SimpleDocTemplate(buf,pagesize=A4,leftMargin=40,rightMargin=40,topMargin=40,bottomMargin=40)
    items=[]
    def para(text,style="Normal"):
        return Paragraph(escape(str(text)),styles[style])
    def heading(text):
        items.append(para(text,"Heading2"))
    def table(headers,rows,widths):
        data=[headers]+[[para(display(v)) for v in row] for row in rows]
        t=Table(data,colWidths=widths,repeatRows=1)
        t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#14213D")),
            ("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
            ("VALIGN",(0,0),(-1,-1),"TOP"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F1F5F9")]),
            ("BOTTOMPADDING",(0,0),(-1,-1),7),("TOPPADDING",(0,0),(-1,-1),7)]))
        items.extend([t,Spacer(1,12)])
    items.extend([para("VELTRIX","Title"),para("Business Performance Report","Heading2"),para(f"Dataset: {name}"),
        para(f"Period: {df.order_date.min():%Y-%m-%d} to {df.order_date.max():%Y-%m-%d}"),
        para(f"Currency: {currency or 'Source units'}"),Spacer(1,10)])
    heading("Executive summary")
    table(["Metric","Value"],list(kpis(df).items()),[290,210])
    tables,advice,prediction=report_content(df)
    for key in ["annual","countries","states","categories","products","customers","segments","shipping","priorities"]:
        data=tables[key]
        if data.empty:
            continue
        heading(key.title()+" performance")
        cols=[c for c in data.columns if c in ("year","country","state","category","product_name","product_id","customer_id","customer_name","segment","ship_mode","order_priority")]
        if len(cols)==0:
            continue
        rows=[]
        for _,r in data.head(10).iterrows():
            row=[" / ".join(display(r[c]) for c in cols),r.revenue]
            if "profit" in data:
                row.append(r.profit)
            rows.append(row)
        table(["Group","Revenue","Profit"] if "profit" in data else ["Group","Revenue"],rows,[280,110,110] if "profit" in data else [340,160])
    heading("Smart business insights")
    for item in advice:
        items.append(KeepTogether([para(item["title"],"Heading3"),para(item["message"]),para("Recommended action: "+item["recommendation"]),Spacer(1,7)]))
    heading("Six-month sales forecast")
    if prediction["error"]:
        items.append(para(prediction["error"]))
    else:
        table(["Month","Predicted revenue"],[(r["month"],r["predicted_revenue"]) for r in prediction["forecast"]],[290,210])
        m=prediction["metrics"]
        items.append(para(f"Holdout MAE: {m['MAE']:,.2f}; R2: {m['R2']:.4f}; seasonal baseline MAE: {m['seasonal_baseline_MAE']:,.2f}."))
    items.append(para("Forecasts are estimates and may be unreliable. Recommendations are rule-based. Review data completeness and currency before making decisions."))
    def footer(canvas,doc):
        canvas.setFont("Helvetica",8)
        canvas.drawString(40,20,"VELTRIX | Business Intelligence")
        canvas.drawRightString(A4[0]-40,20,f"Page {doc.page}")
    document.build(items,onFirstPage=footer,onLaterPages=footer)
    return buf.getvalue()
