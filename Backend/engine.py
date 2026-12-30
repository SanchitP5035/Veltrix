from io import BytesIO
from pathlib import Path
import math
import re
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

ALIASES = {
    "sales": ["sales", "revenue", "sales_amount", "total_amount", "net_sales"],
    "profit": ["profit", "net_profit", "earnings"],
    "order_id": ["order_id", "invoice_id", "invoice_number", "transaction_id"],
    "order_date": ["order_date", "invoice_date", "purchase_date", "sales_date", "date"],
    "quantity": ["quantity", "qty", "units", "units_sold"],
    "customer_id": ["customer_id", "client_id", "buyer_id"],
    "customer_name": ["customer_name", "client_name", "buyer", "customer"],
    "product_name": ["product_name", "product", "item_name", "item"],
    "product_id": ["product_id", "item_id", "sku"],
    "category": ["category", "product_category"],
    "sub_category": ["sub_category", "subcategory"],
    "country": ["country", "country_name"],
    "state": ["state", "province"],
    "city": ["city", "city_name"],
    "region": ["region", "sales_region"],
    "market": ["market", "sales_market"],
    "discount": ["discount", "discount_rate", "discount_percentage"],
    "segment": ["segment", "customer_segment"],
    "ship_date": ["ship_date", "shipping_date", "dispatch_date"],
    "ship_mode": ["ship_mode", "shipping_method", "shipping_mode"],
    "shipping_cost": ["shipping_cost", "freight_cost", "delivery_cost"],
    "order_priority": ["order_priority", "priority"],
    "cost": ["cost", "total_cost", "cost_of_goods_sold", "cogs"],
}

NUMERIC = ["sales", "profit", "quantity", "discount", "shipping_cost", "cost"]
GROUPS = {
    "annual": ["year"], "monthly": ["year_month"], "categories": ["category"],
    "subcategories": ["sub_category"], "countries": ["country"], "markets": ["market"],
    "regions": ["market", "region"], "states": ["country", "state"], 
    "cities": ["country", "state", "city"], "products": ["product_name"],
    "customers": ["customer_id"], "segments": ["segment"], "shipping": ["ship_mode"],
    "priorities": ["order_priority"], "discounts": ["discount"], "dispatch": ["shipping_days"],
}
ROW_LIMIT = 100000
GROUP_LIMIT = 12000

def json_clean(value):
    if isinstance(value, dict):
        return {str(k): json_clean(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_clean(v) for v in value]
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    if value is pd.NA or value is pd.NaT:
        return None
    if isinstance(value, np.generic):
        return json_clean(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value

def records(df):
    return json_clean(df.astype(object).where(df.notna(), None).to_dict("records"))

def read_data(content, name):
    suffix = Path(name).suffix.lower()
    if suffix == ".csv":
        try:
            df = pd.read_csv(BytesIO(content), encoding="utf-8-sig", dtype=str, nrows=ROW_LIMIT+1)
        except UnicodeDecodeError:
            df = pd.read_csv(BytesIO(content), encoding="latin1", dtype=str, nrows=ROW_LIMIT+1)
    elif suffix in (".xlsx", ".xls"):
        df = pd.read_excel(BytesIO(content), dtype=object, nrows=ROW_LIMIT+1)
    else:
        raise ValueError("Choose a CSV, XLSX or XLS file.")
    if len(df) > ROW_LIMIT:
        raise ValueError(f"Maximum supported records: {ROW_LIMIT:,}.")
    df.columns = [re.sub(r"[\s-]+", "_", str(c).strip().lower()) for c in df.columns]
    if df.columns.duplicated().any():
        raise ValueError("Duplicate normalized column names. Rename them in your source file.")
    if df.empty:
        raise ValueError("The file contains no sales records.")
    return df

def detect_columns(df):
    return {target: next(a for a in aliases if a in df.columns)
            for target, aliases in ALIASES.items() if any(a in df.columns for a in aliases)}

def prepare(df, mapping=None, date_format="mdy", discount_unit="fraction"):
    mapping = detect_columns(df) if mapping is None else mapping
    if not isinstance(mapping, dict) or any(k not in ALIASES or not isinstance(v, str) or v not in df.columns for k, v in mapping.items()):
        return None, ["Invalid column mapping."], []
    if len(set(mapping.values())) != len(mapping):
        return None, ["A source column cannot be mapped twice."], []
    errors, warnings = [], []
    for field in ["sales", "order_date"]:
        if field not in mapping:
            errors.append(f"Missing required field: {field}")
    if errors:
        return None, errors, warnings
    out = df[list(mapping.values())].rename(columns={v:k for k,v in mapping.items()}).copy()
    if date_format not in ("mdy", "dmy", "iso") or discount_unit not in ("fraction", "percent"):
        return None, ["Unsupported date format or discount unit."], []
    for c in NUMERIC:
        if c in out:
            out[c] = pd.to_numeric(out[c], errors="coerce")
            bad = int((~np.isfinite(out[c])).sum())
            if bad:
                errors.append(f"{c}: {bad} missing, invalid or infinite numeric values.")
    for c in ["order_date", "ship_date"]:
        if c in out:
            if date_format == "iso":
                out[c] = pd.to_datetime(out[c], errors="coerce", format="ISO8601")
            else:
                original = out[c].astype("string")
                iso = original.str.match(r"^\d{4}-\d{2}-\d{2}(?:$|[T ])", na=False)
                parsed = pd.to_datetime(original.where(~iso), errors="coerce", format="mixed", dayfirst=(date_format=="dmy"))
                out[c] = parsed.where(~iso, pd.to_datetime(original.where(iso), errors="coerce", format="ISO8601"))
            bad = int(out[c].isna().sum())
            if bad:
                errors.append(f"{c}: {bad} invalid or missing dates.")
            if not pd.api.types.is_datetime64_any_dtype(out[c]):
                errors.append(f"{c}: mixed time zones are not supported.")
            elif isinstance(out[c].dtype, pd.DatetimeTZDtype):
                out[c] = out[c].dt.tz_localize(None)
    if "discount" in out:
        if discount_unit == "percent":
            out["discount"] /= 100
        if ((out["discount"] < 0) | (out["discount"] > 1)).any():
            errors.append("Discounts must be within the selected scale (0–1 or 0–100).")
    if "quantity" in out and (out["quantity"] < 0).any():
        warnings.append("Negative quantities detected; review returns.")
    if "shipping_cost" in out and (out["shipping_cost"] < 0).any():
        warnings.append("Negative shipping costs detected; review adjustments.")
    if (out["sales"] < 0).any():
        warnings.append("Negative revenue detected; review returns or refunds.")
    for c in set(out.columns) - set(NUMERIC) - {"order_date","ship_date"}:
        out[c] = out[c].astype("string").str.strip().replace("", pd.NA)
        missing = int(out[c].isna().sum())
        if missing:
            warnings.append(f"{c}: {missing:,} missing values; unknown groups are excluded from distinct counts.")
    duplicates = int(out.duplicated().sum())
    if duplicates:
        warnings.append(f"{duplicates:,} potentially duplicate records retained for review.")
    for c, label in [("profit","Profit"),("customer_id","Unique customer"),("country","Country"),("quantity","Quantity")]:
        if c not in out:
            warnings.append(f"{label} analysis unavailable.")
    if errors:
        return None, errors, warnings
    out["year"] = out.order_date.dt.year
    out["month"] = out.order_date.dt.month
    out["month_name"] = out.order_date.dt.month_name()
    out["quarter"] = out.order_date.dt.quarter
    out["day_name"] = out.order_date.dt.day_name()
    out["year_month"] = out.order_date.dt.strftime("%Y-%m")
    if "ship_date" in out:
        out["shipping_days"] = (out.ship_date - out.order_date).dt.days
        if (out.shipping_days < 0).any():
            warnings.append("Shipping dates before order dates detected; excluded from dispatch-time metrics.")
            out.loc[out.shipping_days < 0, "shipping_days"] = np.nan
    if "profit" in out:
        out["profit_margin"] = out.profit / out.sales.replace(0, np.nan) * 100
        out["profit_status"] = np.select([out.profit>0,out.profit<0],["Profitable","Loss"],default="Break-even")
    if "quantity" in out:
        out["revenue_per_unit"] = out.sales / out.quantity.replace(0, np.nan)
    return out, errors, warnings

def kpis(df):
    revenue = float(df.sales.sum())
    k = {"Total Revenue": revenue, "Total Transactions": len(df)}
    if "profit" in df:
        profit = float(df.profit.sum())
        k.update({"Total Profit": profit, "Profit Margin (%)": profit/revenue*100 if revenue>0 else None,
                  "Loss-Making Transactions": int((df.profit<0).sum())})
    if "order_id" in df:
        count = int(df.order_id.nunique())
        k["Total Orders"] = count
        k["Average Order Value"] = float(df.loc[df.order_id.notna(),"sales"].sum())/count if count else None
    for c, label in [("customer_id","Total Customers"),("country","Total Countries"),("product_id","Total Products")]:
        if c in df:
            k[label] = int(df[c].nunique())
    if "product_id" not in df and "product_name" in df:
        k["Total Products"] = int(df.product_name.nunique())
    for c,label in [("quantity","Total Units Sold"),("shipping_cost","Total Shipping Cost")]:
        if c in df:
            k[label] = float(df[c].sum())
    if "shipping_days" in df:
        k["Average Dispatch Days"] = float(df.shipping_days.mean())
    return json_clean(k)

def analyze(df, cols):
    if not all(c in df for c in cols):
        return pd.DataFrame()
    agg = {"revenue": ("sales","sum"), "records": ("sales","size")}
    for name, c, fn in [("profit","profit","sum"),("orders","order_id","nunique"),
        ("customers","customer_id","nunique"),("quantity","quantity","sum"),
        ("average_discount","discount","mean"),("shipping_cost","shipping_cost","sum"),
        ("average_dispatch_days","shipping_days","mean")]:
        if c in df:
            agg[name] = (c,fn)
    if cols == ["customer_id"] and "customer_name" in df:
        agg["customer_name"] = ("customer_name","first")
    out = df.groupby(cols, dropna=False).agg(**agg).reset_index()
    if "profit" in out:
        out["profit_margin"] = out.profit / out.revenue.where(out.revenue>0) * 100
    if "orders" in out:
        known_revenue = df.loc[df.order_id.notna()].groupby(cols, dropna=False).sales.sum().rename("_known_revenue").reset_index()
        out = out.merge(known_revenue, on=cols, how="left")
        out["average_order_value"] = out.pop("_known_revenue") / out.orders.replace(0,np.nan)
    total = df.sales.sum()
    out["revenue_share"] = out.revenue / total * 100 if total>0 else np.nan
    if "shipping_cost" in out:
        out["shipping_cost_percentage"] = out.shipping_cost / out.revenue.where(out.revenue>0)*100
        if "orders" in out:
            out["shipping_cost_per_order"] = out.shipping_cost / out.orders.replace(0,np.nan)
    return out.sort_values("revenue",ascending=False).reset_index(drop=True)

def group_tables(df):
    groups = {k:list(v) for k,v in GROUPS.items()}
    if "market" not in df:
        groups["regions"] = ["region"]
    if "state" not in df:
        groups["cities"] = ["country","city"]
    if "product_id" in df:
        groups["products"] = ["product_id","product_name"] if "product_name" in df else ["product_id"]
    if "customer_id" not in df:
        groups["customers"] = ["customer_name"]
    return {name:analyze(df,cols) for name,cols in groups.items()}

def insights(df,tables):
    result = []
    def add(kind,title,message,recommendation):
        result.append({"type":kind,"title":title,"message":message,"recommendation":recommendation})
    total = df.sales.sum()
    if "profit" in df:
        if total>0:
            add("Performance","Overall profitability",f"Profit margin is {df.profit.sum()/total*100:.2f}%.","Monitor margins alongside revenue.")
        losses = df[df.profit<0]
        if len(losses):
            add("Warning","Loss-making records",f"{len(losses):,} records generated combined losses of {abs(losses.profit.sum()):,.2f}.","Review pricing, discounts and costs.")
    for key, cols, label in [("countries",["country"],"Country"),("categories",["category"],"Category"),("products",["product_name","product_id"],"Product"),("segments",["segment"],"Segment")]:
        table = tables[key]
        if table.empty:
            continue
        col = next((c for c in cols if c in table),None)
        valid=table[table[col].notna()] if col else table.iloc[:0]
        if valid.empty:
            continue
        best = valid.iloc[0]
        add("Opportunity",f"Leading {label}",f"{best[col]} generated revenue of {best.revenue:,.2f}.","Assess profitability and demand before expanding.")
        if "profit" in valid and (valid.profit<0).any():
            worst=valid.nsmallest(1,"profit").iloc[0]
            add("Warning",f"Loss-making {label}",f"{worst[col]} generated a net loss of {abs(worst.profit):,.2f}.","Investigate pricing, costs and operating conditions.")
    if "discount" in df and "profit" in df and df.discount.nunique()>1 and df.profit.nunique()>1:
        corr=df.discount.corr(df.profit)
        if corr < -.2:
            add("Warning","Discount impact",f"Discount and profit correlation: {corr:.2f}.","Review discount policies; correlation does not establish causation.")
    return result

def forecast(df, months=12):
    monthly=df.groupby(df.order_date.dt.to_period("M")).sales.sum().sort_index()
    dates=monthly.index.to_timestamp()
    historical=[{"month":str(d.date()),"revenue":float(y)} for d,y in zip(dates,monthly)]
    if len(monthly)<24:
        return {"historical":historical,"forecast":[],"error":f"At least 24 months of sales history are required. Found {len(monthly)}."}
    if len(pd.date_range(dates.min(),dates.max(),freq="MS"))!=len(monthly):
        return {"historical":historical,"forecast":[],"error":"Monthly history contains gaps. Verify whether missing months represent zero sales."}
    start=dates.min()
    def features(d):
        d=pd.DatetimeIndex(d)
        return np.column_stack([(d.year-start.year)*12+d.month-start.month,np.sin(2*np.pi*d.month/12),np.cos(2*np.pi*d.month/12)])
    y=monthly.to_numpy(dtype=float)
    split=int(len(y)*.8)
    model=LinearRegression().fit(features(dates[:split]),y[:split])
    pred=model.predict(features(dates[split:]))
    baseline=np.resize(y[split-12:split],len(y)-split)
    metrics={"MAE":float(mean_absolute_error(y[split:],pred)), "R2":float(r2_score(y[split:],pred)),
             "seasonal_baseline_MAE":float(mean_absolute_error(y[split:],baseline)),"test_months":len(y)-split}
    model.fit(features(dates),y)
    future=pd.date_range(dates.max()+pd.offsets.MonthBegin(1),periods=months,freq="MS")
    values=model.predict(features(future))
    return json_clean({"historical":historical,"forecast":[{"month":str(d.date()),"predicted_revenue":float(v)} for d,v in zip(future,values)],"metrics":metrics,"error":None})

def process(df,name,mapping,warnings,currency):
    tables=group_tables(df)
    out={}
    truncated={}
    for key, table in tables.items():
        if key in ("annual","monthly","discounts","dispatch") and not table.empty:
            table=table.sort_values(table.columns[0])
        truncated[key]=len(table)>GROUP_LIMIT
        out[key]=records(table.head(GROUP_LIMIT))
    customer_table=tables["customers"]
    repeat=int(((customer_table.orders>1) & customer_table[customer_table.columns[0]].notna()).sum()) if "orders" in customer_table else None
    discount_corr=None
    if "discount" in df and "profit" in df and df.discount.nunique()>1 and df.profit.nunique()>1:
        discount_corr=float(df.discount.corr(df.profit))
    return json_clean({"status":"success","dataset_name":name,"rows":len(df),"columns":len(df.columns),
        "mapping":mapping,"warnings":warnings,"currency":currency,"kpis":kpis(df),"analytics":out,
        "group_counts":{k:len(v) for k,v in tables.items()},"truncated":truncated,"repeat_customers":repeat,
        "discount_correlation":discount_corr,"insights":insights(df,tables),"forecasting":forecast(df),
        "date_range":{"start":str(df.order_date.min().date()),"end":str(df.order_date.max().date())},
        "preview":records(df.head(10))})
