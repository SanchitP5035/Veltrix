from pathlib import Path
import json
import os
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, FileResponse
from starlette.concurrency import run_in_threadpool
from .engine import read_data, detect_columns, prepare, process, ALIASES, records
from .reports import pdf_report, excel_report

ROOT = Path(__file__).resolve().parent.parent
DEMO = ROOT / "Dataset" / "global_sales_data.csv"
MAX_FILE = 20*1024*1024
CURRENCIES = {"","INR","USD","EUR","GBP","JPY","AED","AUD","CAD","CNY","SGD","CHF","BRL","ZAR","MXN"}
app=FastAPI(title="Veltrix API",version="2.0.0")
app.add_middleware(CORSMiddleware,
    allow_origins=[x.strip() for x in os.getenv("VELTRIX_ORIGINS","http://localhost:5173,http://127.0.0.1:5173").split(",") if x.strip()],
    allow_methods=["GET","POST"],allow_headers=["*"],allow_credentials=False)

@app.get("/")
def home():
    return {"application":"Veltrix","status":"online"}

@app.get("/health")
def health():
    return {"status":"healthy","engine":"Veltrix Analytics Engine"}

async def source(file, demo):
    if demo:
        if not DEMO.is_file():
            raise HTTPException(404,"Demo dataset not found.")
        return await run_in_threadpool(DEMO.read_bytes), "Global Superstore Demo", "global_sales_data.csv"
    if file is None:
        raise HTTPException(400,"Select a CSV or Excel file.")
    name=Path((file.filename or "dataset").replace("\\","/")).name
    try:
        content=await file.read(MAX_FILE+1)
    finally:
        await file.close()
    if not content:
        raise HTTPException(400,"File is empty.")
    if len(content)>MAX_FILE:
        raise HTTPException(413,"Maximum file size is 20 MB.")
    return content,name,name

def load(content, filename):
    try:
        return read_data(content,filename)
    except (ValueError,ImportError) as exc:
        raise HTTPException(400,str(exc))
    except Exception:
        raise HTTPException(400,"Could not read the spreadsheet. Check its format.")

def build(df,mapping_text,date_format,discount_unit,currency):
    if currency not in CURRENCIES:
        raise HTTPException(400,"Unsupported currency.")
    try:
        mapping=json.loads(mapping_text) if mapping_text else detect_columns(df)
    except json.JSONDecodeError:
        raise HTTPException(400,"Invalid column mapping.")
    prepared,errors,warnings=prepare(df,mapping,date_format,discount_unit)
    return prepared,mapping,errors,warnings

@app.post("/inspect")
async def inspect_file(file:UploadFile=File(...)):
    content,name,filename=await source(file,False)
    df=await run_in_threadpool(load,content,filename)
    return {"dataset_name":name,"rows":len(df),"columns":list(df.columns),"mapping":detect_columns(df),
        "fields":list(ALIASES),"preview":records(df.head(5))}

def analyze_file(content,name,filename,mapping,date_format,discount_unit,currency):
    df=load(content,filename)
    df,mapping,errors,warnings=build(df,mapping,date_format,discount_unit,currency)
    if errors:
        return {"status":"validation_failed","dataset_name":name,"mapping":mapping,"errors":errors,"warnings":warnings}
    return process(df,name,mapping,warnings,currency)

@app.post("/upload")
async def upload(file:UploadFile=File(...),mapping:str=Form(""),currency:str=Form(""),date_format:str=Form("mdy"),discount_unit:str=Form("fraction")):
    content,name,filename=await source(file,False)
    return await run_in_threadpool(analyze_file,content,name,filename,mapping,date_format,discount_unit,currency)

@app.get("/demo")
async def demo():
    content,name,filename=await source(None,True)
    return await run_in_threadpool(analyze_file,content,name,filename,"","mdy","fraction","USD")

@app.get("/map")
def map_data():
    path=ROOT/"Dataset"/"optimized_world_map.geojson"
    if os.getenv("VELTRIX_ENABLE_LOCAL_MAP")!="1" or not path.is_file():
        raise HTTPException(404,"Local map is disabled or unavailable.")
    return FileResponse(path,media_type="application/geo+json")

def make_report(content,name,filename,mapping,date_format,discount_unit,currency,fmt,filters):
    df=load(content,filename)
    df,_,errors,_=build(df,mapping,date_format,discount_unit,currency)
    if errors:
        raise HTTPException(400,"; ".join(errors))
    try:
        selected=json.loads(filters)
        if not isinstance(selected,dict):
            raise ValueError()
        for col, values in selected.items():
            if col not in {"year","country","category"} or not isinstance(values,list):
                raise ValueError()
            if values and col in df:
                df=df[df[col].astype(str).isin([str(v) for v in values])]
    except (ValueError,TypeError):
        raise HTTPException(400,"Invalid report filters.")
    if df.empty:
        raise HTTPException(400,"No records match selected filters.")
    return pdf_report(df,name,currency) if fmt=="pdf" else excel_report(df,name,currency)

@app.post("/reports/{fmt}")
async def report(fmt:str,file:Optional[UploadFile]=File(None),demo:bool=Form(False),mapping:str=Form(""),currency:str=Form(""),date_format:str=Form("mdy"),discount_unit:str=Form("fraction"),filters:str=Form("{}")):
    if fmt not in ("pdf","xlsx"):
        raise HTTPException(400,"Choose PDF or XLSX.")
    content,name,filename=await source(file,demo)
    if demo:
        date_format,discount_unit,currency="mdy","fraction","USD"
    result=await run_in_threadpool(make_report,content,name,filename,mapping,date_format,discount_unit,currency,fmt,filters)
    mime="application/pdf" if fmt=="pdf" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    return Response(result,media_type=mime,headers={"Content-Disposition":f'attachment; filename="Veltrix_Report.{fmt}"'})
