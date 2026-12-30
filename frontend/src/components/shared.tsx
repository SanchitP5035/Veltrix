import { useMemo, useState } from 'react'
import type { ReactNode } from 'react'
import { motion } from 'motion/react'
import { Activity, ArrowUpRight, Database, Search, AlertTriangle, TrendingUp, ChevronLeft, ChevronRight } from 'lucide-react'
import { ResponsiveContainer, AreaChart, Area, CartesianGrid, XAxis, YAxis, Tooltip, Legend, BarChart, Bar, Cell, ReferenceLine } from 'recharts'
import type { DatasetResponse, Row } from './types'

export const palette = ['#818cf8','#22d3ee','#34d399','#fbbf24','#c084fc','#60a5fa','#fb7185']
export const panel = 'min-w-0 rounded-2xl border border-white/[0.07] bg-[#111b2e] p-5 lg:p-6'
export const button = 'rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-500 disabled:opacity-40 disabled:cursor-not-allowed transition'
export const control = 'rounded-xl border border-white/10 bg-[#0c1526] px-3 py-2.5 text-sm text-slate-200 outline-none focus:border-indigo-400'
export const tooltip = { backgroundColor:'#0c1526', border:'1px solid #334155',borderRadius:12,color:'#f8fafc' }

export function money(value: unknown, currency?: string, compact=false) {
  if (value == null || !Number.isFinite(Number(value))) return 'N/A'
  return new Intl.NumberFormat(currency === 'INR' ? 'en-IN':'en-US',{
    ...(currency ? {style:'currency' as const, currency}:{}),
    notation:compact?'compact':'standard', maximumFractionDigits:compact?1:2
  }).format(Number(value))
}
export function number(value: unknown) {
  return value == null || !Number.isFinite(Number(value)) ? 'N/A' : Number(value).toLocaleString(undefined,{maximumFractionDigits:2})
}
export function pct(value: unknown) {
  return value == null || !Number.isFinite(Number(value)) ? 'N/A' : Number(value).toFixed(2)+'%'
}
export function label(value: unknown) {return value == null || value === '' ? 'Unknown' : String(value)}
export function pretty(key:string) {return key.replace(/_/g,' ').replace(/\b\w/g,c=>c.toUpperCase())}
export function hasProfit(d:DatasetResponse) {return d.kpis['Total Profit'] != null}
export function rows(d:DatasetResponse,key:string) {return d.analytics[key] || []}
export function average(value:unknown) {return value == null ? 'N/A' : pct(Number(value)*100)}
export function Empty({text,action}:{text:string;action?:()=>void}) {
  return <div className={panel+' py-16 text-center'}>
    <Database className="mx-auto mb-4 text-indigo-400" size={36}/>
    <p className="text-slate-300">{text}</p>
    {action && <button className={button+' mt-5'} onClick={action}>Connect business data</button>}
  </div>
}
export function Hero({title,subtitle,dataset}:{title:string;subtitle:string;dataset:DatasetResponse}) {
  return <section className="relative overflow-hidden rounded-3xl border border-indigo-500/15 bg-gradient-to-br from-[#1b284b] via-[#111c32] to-[#0c1526] p-7 lg:p-9">
    <div className="pointer-events-none absolute -right-20 -top-32 h-80 w-80 rounded-full bg-indigo-500/15 blur-3xl"/>
    <div className="relative flex flex-wrap items-center justify-between gap-4">
      <div><h2 className="text-2xl font-bold tracking-tight lg:text-3xl">{title}</h2><p className="mt-3 max-w-2xl text-sm leading-6 text-slate-400">{subtitle}</p></div>
      <div className="min-w-0 rounded-xl border border-white/10 bg-black/10 p-4 text-xs">
        <p className="break-all font-semibold text-indigo-200">{dataset.dataset_name}</p>
        <p className="mt-2 text-slate-400">{dataset.date_range.start} — {dataset.date_range.end}</p>
        <p className="mt-1 text-slate-400">{dataset.rows.toLocaleString()} records · {dataset.currency || 'Source units'}</p>
      </div>
    </div>
  </section>
}
export function KPIs({
  items
}: {
  items: {
    name: string
    value: string
    detail?: string
    color?: string
    destination?: string
    onClick?: () => void
  }[]
}) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4">
      {items.map((item, i) => (
        <motion.div
          key={item.name}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * .04 }}
          whileHover={{ y: -3 }}
          className={panel + ' hover:border-indigo-400/30'}
        >
          <div className="flex items-center justify-between">
            <div
              className="rounded-xl p-3"
              style={{
                color: item.color || palette[i % palette.length],
                backgroundColor:
                  (item.color || palette[i % palette.length]) + '18'
              }}
            >
              <Activity size={20} />
            </div>

            {item.onClick && (
              <button
                type="button"
                onClick={item.onClick}
                title={`Open ${item.destination || item.name}`}
                aria-label={`Open ${item.destination || item.name} for ${item.name}`}
                className="rounded-lg p-2 text-slate-400 transition-all hover:bg-indigo-500/20 hover:text-indigo-300 focus-visible:outline-2 focus-visible:outline-indigo-400"
              >
                <ArrowUpRight size={19} />
              </button>
            )}
          </div>

          <p className="mt-4 text-sm text-slate-400">
            {item.name}
          </p>

          <div className="mt-2 break-words text-2xl font-bold tabular-nums">
            {item.value}
          </div>

          {item.detail && (
            <p className="mt-2 text-xs text-slate-500">
              {item.detail}
            </p>
          )}
        </motion.div>
      ))}
    </div>
  )
}

export function Trend({data,x='year_month',currency,profit=true,title='Revenue and profit trends'}:{data:Row[];x?:string;currency?:string;profit?:boolean;title?:string}) {
  return <section className={panel}><h3 className="text-lg font-semibold">{title}</h3>
    {data.length===0 ? <p className="py-16 text-center text-slate-400">No trend data available.</p>:<div className="mt-5 h-[310px]">
      <ResponsiveContainer width="100%" height="100%"><AreaChart data={data}>
        <defs><linearGradient id="revenueFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#818cf8" stopOpacity={.4}/><stop offset="100%" stopColor="#818cf8" stopOpacity={.02}/></linearGradient></defs>
        <CartesianGrid stroke="#26354b" strokeDasharray="4 4" vertical={false}/><XAxis dataKey={x} stroke="#94a3b8" fontSize={11}/><YAxis tickFormatter={v=>money(v,undefined,true)} stroke="#94a3b8" width={68} fontSize={11}/>
        <Tooltip contentStyle={tooltip} itemStyle={{color:'#e2e8f0'}} formatter={v=>money(v,currency)}/><Legend/>
        <Area type="linear" dataKey="revenue" name="Revenue" stroke="#818cf8" strokeWidth={3} fill="url(#revenueFill)" dot={data.length===1}/>
        {profit && <Area type="linear" dataKey="profit" name="Profit" stroke="#34d399" strokeWidth={2} fill="#34d399" fillOpacity={.08} dot={data.length===1}/>}
      </AreaChart></ResponsiveContainer>
    </div>}
  </section>
}
export function Ranking({data,nameKey='name',valueKey='revenue',currency,title,limit=10}:{data:Row[];nameKey?:string;valueKey?:string;currency?:string;title:string;limit?:number}) {
  const selected=data.filter(r=>r[valueKey]!=null && Number.isFinite(Number(r[valueKey]))).slice(0,limit)
  const maximum=Math.max(1,...selected.map(r=>Math.abs(Number(r[valueKey]))))
  return <section className={panel}><h3 className="text-lg font-semibold">{title}</h3>
    {selected.length===0?<p className="py-12 text-sm text-slate-400">No matching records.</p>:
    <div className="mt-5 space-y-4">{selected.map((r,i)=><div key={i}>
      <div className="mb-2 flex justify-between gap-4 text-sm"><span className="min-w-0 break-words text-slate-300">{label(r[nameKey])}</span><span className="shrink-0 font-semibold tabular-nums">{valueKey==='profit_margin'?pct(r[valueKey]):valueKey==='revenue'||valueKey==='profit'||valueKey.includes('cost')?money(r[valueKey],currency):number(r[valueKey])}</span></div>
      <div className="h-2 overflow-hidden rounded-full bg-[#25334a]"><motion.div initial={{width:0}} animate={{width:Math.abs(Number(r[valueKey]))/maximum*100+'%'}} transition={{duration:.55}} className={'h-full rounded-full '+(Number(r[valueKey])<0?'bg-rose-400':'bg-gradient-to-r from-indigo-500 to-cyan-400')}/></div>
    </div>)}</div>}
  </section>
}
export function CompareBars({data,x,value='revenue',currency,title}:{data:Row[];x:string;value?:string;currency?:string;title:string}) {
  return <section className={panel}><h3 className="text-lg font-semibold">{title}</h3>{data.length?<div className="mt-5 h-[290px]">
    <ResponsiveContainer width="100%" height="100%"><BarChart data={data}><CartesianGrid stroke="#26354b" vertical={false}/><XAxis dataKey={x} stroke="#94a3b8" fontSize={10}/><YAxis stroke="#94a3b8" tickFormatter={v=>money(v,undefined,true)} fontSize={11}/><Tooltip contentStyle={tooltip} formatter={v=>currency?money(v,currency):number(v)}/><ReferenceLine y={0} stroke="#64748b"/><Bar dataKey={value} radius={[5,5,0,0]}>{data.map((r,i)=><Cell key={i} fill={Number(r[value])<0?'#fb7185':'#818cf8'}/>)}</Bar></BarChart></ResponsiveContainer></div>:<p className="py-12 text-slate-400">No data available.</p>}</section>
}
function csvCell(value:unknown) {
  let s=value==null?'':String(value)
  if(typeof value==='string' && /^[\s]*[=+\-@]/.test(s)) s="'"+s
  return '"'+s.replace(/"/g,'""')+'"'
}
export function download(data:Blob,name:string) {
  const url=URL.createObjectURL(data)
  const a=document.createElement('a')
  a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove()
  setTimeout(()=>URL.revokeObjectURL(url),1000)
}
export function downloadCSV(data:Row[],name:string) {
  if(!data.length)return
  const keys=Object.keys(data[0])
  download(new Blob([keys.map(csvCell).join(',')+'\n'+data.map(r=>keys.map(k=>csvCell(r[k])).join(',')).join('\n')],{type:'text/csv;charset=utf-8'}),name)
}
export function DataTable({data,title='Performance details',currency,columns,filename,searchable=true}:{data:Row[];title?:string;currency?:string;columns?:string[];filename?:string;searchable?:boolean}) {
  const [search,setSearch]=useState('')
  const [page,setPage]=useState(0)
  const [sort,setSort]=useState<{key:string;asc:boolean}|null>(null)
  const keys=columns||Object.keys(data[0]||{})
  const filtered=useMemo(()=>{
    const q=search.toLowerCase()
    const list=data.filter(r=>!q||Object.values(r).some(v=>String(v??'').toLowerCase().includes(q)))
    if(sort)list.sort((a,b)=>{const av=a[sort.key],bv=b[sort.key];return (typeof av==='number'&&typeof bv==='number'?av-bv:String(av??'').localeCompare(String(bv??'')))*(sort.asc?1:-1)})
    return list
  },[data,search,sort])
  const size=15
  const pages=Math.max(1,Math.ceil(filtered.length/size))
  const current=Math.min(page,pages-1)
  function display(r:Row,k:string){
    const v=r[k]
    if(v==null)return '—'
    if(['revenue','profit','sales','shipping_cost','shipping_cost_per_order','average_order_value','predicted_revenue'].includes(k))return money(v,currency)
    if(k==='average_discount'||k==='discount')return average(v)
    if(k.includes('margin')||k.includes('share')||k.includes('percentage')||k==='growth')return pct(v)
    return typeof v==='number'?number(v):String(v)
  }
  return <section className={panel}><div className="flex flex-wrap justify-between items-center gap-3"><h3 className="font-semibold text-lg">{title}</h3><div className="flex flex-wrap gap-2 items-center">
    {searchable&&<label className={control+' flex items-center gap-2'}><Search size={15}/><input aria-label="Search records" className="w-36 bg-transparent outline-none" value={search} onChange={e=>{setSearch(e.target.value);setPage(0)}} placeholder="Search records"/></label>}
    {filename&&<button disabled={!filtered.length} className={button} onClick={()=>downloadCSV(filtered,filename)}>Export CSV</button>}
  </div></div>
  <div className="mt-5 overflow-x-auto rounded-xl border border-white/5"><table className="min-w-full whitespace-nowrap text-left text-xs"><thead className="bg-[#0c1526]"><tr>{keys.map(k=><th key={k} className="px-4 py-3 text-indigo-200"><button onClick={()=>{setSort({key:k,asc:sort?.key===k?!sort.asc:true});setPage(0)}}>{pretty(k)} {sort?.key===k?(sort.asc?'↑':'↓'):''}</button></th>)}</tr></thead><tbody>
    {filtered.slice(current*size,current*size+size).map((r,i)=><tr key={i} className="border-t border-white/5 hover:bg-white/5">{keys.map(k=><td key={k} className={'px-4 py-3 '+(k==='profit'&&Number(r[k])<0?'text-rose-300':'text-slate-300')}>{display(r,k)}</td>)}</tr>)}
  </tbody></table>{!filtered.length&&<p className="p-6 text-slate-400">No records match.</p>}</div>
  <div className="mt-4 flex items-center justify-between gap-2 text-xs text-slate-400"><span>{filtered.length.toLocaleString()} records · Page {current+1} / {pages}</span><div className="flex gap-2"><button aria-label="Previous page" className={control} disabled={current===0} onClick={()=>setPage(current-1)}><ChevronLeft size={14}/></button><button aria-label="Next page" className={control} disabled={current+1>=pages} onClick={()=>setPage(current+1)}><ChevronRight size={14}/></button></div></div></section>
}
export function InsightCards({data}:{data:DatasetResponse['insights']}) {
  return <div className="grid gap-3 lg:grid-cols-2">{data.map((item,i)=>{
    const risk=item.type==='Warning', Icon=risk?AlertTriangle:TrendingUp
    return <div key={i} className="flex items-start gap-3 rounded-xl border border-white/5 bg-[#0c1526] p-4"><div className={'rounded-xl p-3 '+(risk?'bg-amber-500/10 text-amber-300':'bg-emerald-500/10 text-emerald-300')}><Icon size={19}/></div><div className="min-w-0"><p className="text-xs text-slate-400">{item.type}</p><h4 className="mt-1 font-semibold">{item.title}</h4><p className="mt-2 break-words text-sm text-slate-300">{item.message}</p><p className="mt-2 text-xs leading-5 text-indigo-300">{item.recommendation}</p></div></div>
  })}</div>
}
export function Truncation({dataset,group}:{dataset:DatasetResponse;group:string}) {return dataset.truncated[group]?<p className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-3 text-sm text-amber-300">Showing the highest-revenue {rows(dataset,group).length.toLocaleString()} of {dataset.group_counts[group].toLocaleString()} groups. Use a full report for remaining groups. Rankings based on this returned subset.</p>:null}
export function Select({label:caption,value,onChange,options}:{label:string;value:string;onChange:(v:string)=>void;options:{value:string;label:string}[]}) {
  return <label className="flex flex-col gap-1 text-xs text-slate-400">{caption}<select className={control} value={value} onChange={e=>onChange(e.target.value)}>{options.map(o=><option key={o.value} value={o.value}>{o.label}</option>)}</select></label>
}
export function Page({children}:{children:ReactNode}) {return <motion.div initial={{opacity:0,y:8}} animate={{opacity:1,y:0}} className="space-y-6">{children}</motion.div>}
