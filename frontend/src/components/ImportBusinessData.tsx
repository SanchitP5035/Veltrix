import { useRef, useState } from 'react'
import { UploadCloud, FileSpreadsheet, CheckCircle2, AlertCircle, Loader2, Database } from 'lucide-react'
import { API, apiFetch, sourceForm } from './types'
import type { DatasetResponse, Source, Row } from './types'
import { panel, button, DataTable, Select, Page } from './shared'
export type { DatasetResponse } from './types'

type Inspection={dataset_name:string;rows:number;columns:string[];fields:string[];mapping:Record<string,string>;preview:Row[]}
interface Props {onDataLoaded:(d:DatasetResponse,s:Source)=>void;onViewDashboard:()=>void;connected:DatasetResponse|null}
const currencies=['INR','USD','EUR','GBP','JPY','AED','AUD','CAD','CNY','SGD','CHF','BRL','ZAR','MXN']
export default function ImportBusinessData({onDataLoaded,onViewDashboard,connected}:Props) {
  const input=useRef<HTMLInputElement>(null)
  const [file,setFile]=useState<File>()
  const [inspection,setInspection]=useState<Inspection>()
  const [mapping,setMapping]=useState<Record<string,string>>({})
  const [currency,setCurrency]=useState('')
  const [dateFormat,setDateFormat]=useState('mdy')
  const [discountUnit,setDiscountUnit]=useState('fraction')
  const [busy,setBusy]=useState(false)
  const [drag,setDrag]=useState(false)
  const [error,setError]=useState('')
  const [result,setResult]=useState<DatasetResponse>()
  async function choose(f:File) {
    if(busy)return
    setFile(undefined);setInspection(undefined);setResult(undefined);setError('')
    if(!/\.(csv|xlsx|xls)$/i.test(f.name)||!f.size||f.size>20*1024*1024){setError('Choose a non-empty CSV or Excel file up to 20 MB.');return}
    setBusy(true)
    try {
      const form=new FormData();form.append('file',f)
      const info:Inspection=await (await apiFetch('/inspect',{method:'POST',body:form})).json()
      setFile(f);setInspection(info);setMapping(info.mapping)
    }catch(e){setError(String(e instanceof Error?e.message:e)+' Check the backend at '+API)}
    finally{setBusy(false)}
  }
  async function connect(demo=false) {
    if(busy)return
    if(!demo&&!file)return
    if(!demo&&(!mapping.sales||!mapping.order_date)){setError('Map both Sales and Order Date.');return}
    if(!demo&&new Set(Object.values(mapping)).size!==Object.keys(mapping).length){setError('Use each source column only once.');return}
    setError('');setResult(undefined);setBusy(true)
    const source:Source={file:demo?undefined:file,demo,mapping:demo?{}:mapping,currency:demo?'USD':currency,date_format:demo?'mdy':dateFormat,discount_unit:demo?'fraction':discountUnit}
    try {
      const data:DatasetResponse=await (await apiFetch(demo?'/demo':'/upload',demo?undefined:{method:'POST',body:sourceForm(source)})).json()
      if(data.status!=='success'){setError((data.errors||['Validation failed']).join('\n'));return}
      source.mapping=data.mapping
      setResult(data);onDataLoaded(data,source)
    }catch(e){setError(e instanceof Error?e.message:'Unable to process data. Check that the backend is running.')}
    finally{setBusy(false)}
  }
  return <Page>
    <section className="rounded-3xl border border-indigo-400/15 bg-gradient-to-br from-[#1b284b] to-[#0c1526] p-8"><h2 className="text-3xl font-bold">Connect your business data.</h2><p className="mt-3 text-sm text-slate-400">Upload a spreadsheet, confirm column meanings, and generate business intelligence.</p></section>
    <div className="grid gap-5 xl:grid-cols-3"><section className={panel+' xl:col-span-2'}>
      <h3 className="text-lg font-semibold">Upload business dataset</h3>
      <input type="file" accept=".csv,.xlsx,.xls" ref={input} className="hidden" disabled={busy} onChange={e=>{const f=e.target.files?.[0];if(f)void choose(f);e.target.value=''}}/>
      <div onDragOver={e=>{e.preventDefault();setDrag(true)}} onDragLeave={()=>setDrag(false)} onDrop={e=>{e.preventDefault();setDrag(false);const f=e.dataTransfer.files[0];if(f)void choose(f)}} className={'mt-5 rounded-2xl border-2 border-dashed p-8 text-center '+(drag?'border-indigo-400 bg-indigo-500/10':'border-slate-700 bg-[#0c1526]')}>
        <UploadCloud size={42} className="mx-auto text-indigo-400"/><h4 className="mt-4 font-semibold">Drag and drop your file here</h4><p className="my-3 text-xs text-slate-400">CSV, XLSX, XLS · 20 MB · 100,000 rows maximum</p><button disabled={busy} className={button} onClick={()=>input.current?.click()}>Browse files</button>
      </div>
      {file&&<p className="mt-4 flex gap-2 items-center break-all text-sm text-emerald-300"><FileSpreadsheet size={18}/>{file.name} · {(file.size/1024).toFixed(1)} KB</p>}
      <div className="mt-5 grid gap-3 md:grid-cols-3">
        <Select label="Dataset currency" value={currency} onChange={setCurrency} options={[{value:'',label:'Source units (unspecified)'},...currencies.map(v=>({value:v,label:v}))]}/>
        <Select label="Date interpretation" value={dateFormat} onChange={setDateFormat} options={[{value:'mdy',label:'Month/day/year'},{value:'dmy',label:'Day/month/year'},{value:'iso',label:'ISO year-month-day'}]}/>
        <Select label="Discount scale" value={discountUnit} onChange={setDiscountUnit} options={[{value:'fraction',label:'0.20 = 20%'},{value:'percent',label:'20 = 20%'}]}/>
      </div>
      <p className="mt-3 text-xs text-slate-400">Currency labels existing amounts; it does not convert currencies. Confirm regional date formats before processing.</p>
    </section><aside className={panel}><Database size={32} className="text-cyan-400"/><h3 className="mt-4 font-semibold text-lg">Global Superstore demo</h3><p className="mt-3 text-sm leading-6 text-slate-400">Explore historical sample data covering 51,290 records and 147 countries and territories.</p><button disabled={busy} className={button+' mt-5 w-full'} onClick={()=>void connect(true)}>Load demo dataset</button><div className="mt-5 border-t border-white/10 pt-4 text-xs leading-6 text-amber-200">Prototype: upload sample or non-confidential data only. Data stays in the active application session; reports reprocess your selected file.</div></aside></div>
    {inspection&&<section className={panel}><h3 className="text-lg font-semibold">Review column mapping</h3><p className="mt-2 text-sm text-slate-400">{inspection.rows.toLocaleString()} records. Sales and order date are required; other fields are optional.</p>
      <fieldset disabled={busy} className="mt-5 grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">{inspection.fields.map(target=><Select key={target} label={target.replace(/_/g,' ') + (['sales','order_date'].includes(target)?' *':'')} value={mapping[target]||''} onChange={v=>setMapping(old=>{const next={...old};if(v)next[target]=v;else delete next[target];return next})} options={[{value:'',label:'Not available'},...inspection.columns.map(c=>({value:c,label:c}))]}/>)}</fieldset>
      <button className={button+' mt-6 w-full'} disabled={busy||!mapping.sales||!mapping.order_date} onClick={()=>void connect()}>Validate and analyze business data</button>
    </section>}
    {inspection&&<DataTable title="Source preview" data={inspection.preview} searchable={false}/>}
    {busy&&<div role="status" className={panel+' flex gap-3 items-center'}><Loader2 className="animate-spin text-indigo-300"/>Processing dataset. Please wait…</div>}
    {error&&<div role="alert" className="flex items-start gap-3 whitespace-pre-line rounded-xl border border-rose-400/20 bg-rose-500/10 p-4 text-rose-200"><AlertCircle className="shrink-0"/>{error}</div>}
    {result&&<><div className={panel+' border-emerald-400/20'}><div className="flex flex-wrap items-center justify-between gap-3"><div><h3 className="flex gap-2 items-center text-lg font-semibold text-emerald-300"><CheckCircle2/>Dataset successfully processed</h3><p className="mt-2 text-sm text-slate-400">{result.dataset_name} · {result.rows.toLocaleString()} records · {result.columns} columns · {Object.keys(result.mapping).length} mapped fields</p></div><button className={button} onClick={onViewDashboard}>View Executive Dashboard</button></div>{result.warnings.map((w,i)=><p key={i} className="mt-2 text-sm text-amber-300">{w}</p>)}</div><DataTable title="Processed data preview" data={result.preview} searchable={false}/></>}
    {!result&&connected&&<p className="text-sm text-slate-400">Currently connected: {connected.dataset_name}. A failed upload does not replace it.</p>}
  </Page>
}
