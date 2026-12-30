import { useState } from 'react'
import { FileText, FileSpreadsheet, Loader2 } from 'lucide-react'
import type { PageProps, Source } from './types'
import { apiFetch, sourceForm } from './types'
import { Page, Hero, panel, button, Select, download, rows } from './shared'
export default function ReportsDashboard({dataset:d,source}:{source:Source}&PageProps){
  const [year,setYear]=useState(''),[country,setCountry]=useState(''),[category,setCategory]=useState('')
  const [busy,setBusy]=useState(''),[error,setError]=useState(''),[success,setSuccess]=useState('')
  async function report(fmt:'pdf'|'xlsx'){
    setBusy(fmt);setError('');setSuccess('')
    try {
      const form=sourceForm(source)
      form.append('filters',JSON.stringify({year:year?[year]:[],country:country?[country]:[],category:category?[category]:[]}))
      const response=await apiFetch('/reports/'+fmt,{method:'POST',body:form})
      download(await response.blob(),'Veltrix_Report.'+fmt)
      setSuccess(fmt.toUpperCase()+' report generated.')
    } catch(e){setError(e instanceof Error?e.message:'Unable to generate report.')}
    finally{setBusy('')}
  }
  const options=(group:string,key:string)=>[{value:'',label:'All'},...rows(d,group).filter(r=>r[key]!=null).map(r=>({value:String(r[key]),label:String(r[key])}))]
  return <Page><Hero title="Business report center." subtitle="Generate filtered management reports and detailed analytical workbooks." dataset={d}/><section className={panel}><div className="grid gap-4 sm:grid-cols-3"><Select label="Reporting year" value={year} onChange={setYear} options={options('annual','year')}/><Select label="Country" value={country} onChange={setCountry} options={options('countries','country')}/><Select label="Category" value={category} onChange={setCategory} options={options('categories','category')}/></div><p className="mt-4 text-xs text-slate-400">Reports apply all selected filters together and recalculate from the original dataset. Forecasting may be unavailable for shorter periods.</p></section><div className="grid gap-5 md:grid-cols-2">{([{fmt:'pdf',title:'PDF business report',Icon:FileText,desc:'Management summary, performance rankings, recommendations and forecast.'},{fmt:'xlsx',title:'Excel workbook',Icon:FileSpreadsheet,desc:'Detailed analytical sheets and processed business records.'}] as const).map(({fmt,title,Icon,desc})=><section key={fmt} className={panel}><Icon size={34} className={fmt==='pdf'?'text-rose-300':'text-emerald-300'}/><h3 className="mt-4 text-lg font-semibold">{title}</h3><p className="mt-3 text-sm text-slate-400">{desc}</p><button disabled={!!busy} onClick={()=>void report(fmt)} className={button+' mt-5 flex items-center gap-2'}>{busy===fmt?<><Loader2 className="animate-spin" size={15}/>Generating…</>:'Generate and download'}</button></section>)}</div>{error&&<p role="alert" className="text-rose-300">{error}</p>}{success&&<p role="status" className="text-emerald-300">{success}</p>}<p className="text-xs text-slate-400">Excel reports include underlying processed records. Review before sharing. PDF uses standard fonts and may not display every language correctly.</p></Page>
}
