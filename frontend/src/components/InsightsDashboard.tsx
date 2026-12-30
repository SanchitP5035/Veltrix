import { useState } from 'react'
import type { PageProps } from './types'
import { Page, Hero, KPIs, InsightCards, button, panel, downloadCSV } from './shared'
export default function InsightsDashboard({dataset:d}:PageProps){
  const [filter,setFilter]=useState('All')
  const list=filter==='All'?d.insights:d.insights.filter(i=>i.type===filter)
  return <Page><Hero title="Intelligence that drives growth." subtitle="Automatically identify risks, opportunities and recommended areas to investigate." dataset={d}/><KPIs items={['All','Warning','Opportunity','Performance'].map(type=>({name:type==='All'?'Total insights':type,value:String(type==='All'?d.insights.length:d.insights.filter(i=>i.type===type).length)}))}/><section className={panel}><div className="mb-5 flex flex-wrap justify-between gap-3"><div className="flex flex-wrap gap-2">{['All','Warning','Opportunity','Performance'].map(v=><button key={v} onClick={()=>setFilter(v)} className={'rounded-lg px-3 py-2 text-sm '+(v===filter?'bg-indigo-500/20 text-indigo-200':'text-slate-400 hover:bg-white/5')}>{v}</button>)}</div><button className={button} disabled={!list.length} onClick={()=>downloadCSV(list,'business_insights.csv')}>Export insights</button></div>{list.length?<InsightCards data={list}/>:<p className="text-sm text-slate-400">No matching insights.</p>}</section><p className="text-xs text-slate-400">Rule-based recommendations, not generative AI or guaranteed solutions. Review before making business decisions.</p></Page>
}
