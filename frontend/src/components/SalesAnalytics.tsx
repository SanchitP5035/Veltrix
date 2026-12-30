import { useState } from 'react'
import type { PageProps, Row } from './types'
import { Page, Hero, KPIs, Trend, CompareBars, Ranking, DataTable, rows, money, pct, number, hasProfit, panel, Select } from './shared'
export default function SalesAnalytics({dataset:d}:PageProps){
  const [period,setPeriod]=useState('monthly')
  const annual:Row[]=rows(d,'annual').map((r,i,a)=>({...r,growth:i>0&&Number(r.year)-Number(a[i-1].year)===1&&a[i-1].revenue>0?(r.revenue/a[i-1].revenue-1)*100:null}))
  const monthly=rows(d,'monthly'), discount:Row[]=rows(d,'discounts').map(r=>({...r,discount_percent:Number(r.discount)*100}))
  const years=[...new Set(monthly.map(r=>String(r.year_month).slice(0,4)))]
  const lookup=new Map(monthly.map(r=>[String(r.year_month),Number(r.revenue)]))
  const max=Math.max(1,...monthly.map(r=>Math.abs(Number(r.revenue))))
  return <Page><Hero title="Understand every sale." subtitle="Identify trends, seasonal patterns, profitability and discount performance." dataset={d}/>
    <KPIs items={[{name:'Revenue',value:money(d.kpis['Total Revenue'],d.currency)},{name:'Profit',value:money(d.kpis['Total Profit'],d.currency)},{name:'Average order value',value:money(d.kpis['Average Order Value'],d.currency)},{name:'Latest annual growth',value:pct(annual.at(-1)?.growth),detail:'Recorded annual totals; partial years may not be comparable.'}]}/>
    <div className="flex justify-end"><Select label="Trend period" value={period} onChange={setPeriod} options={[{value:'monthly',label:'Monthly'},{value:'annual',label:'Annual'}]}/></div>
    <Trend data={period==='annual'?annual:monthly} x={period==='annual'?'year':'year_month'} currency={d.currency} profit={hasProfit(d)}/>
    <DataTable data={annual} title="Year-over-year revenue" currency={d.currency} columns={['year','revenue',...(hasProfit(d)?['profit']:[]),'growth']} filename="annual_performance.csv"/>
    <section className={panel}><h3 className="font-semibold text-lg">Monthly revenue heatmap</h3><div className="mt-4 overflow-x-auto"><div className="min-w-[720px]">
      <div className="grid grid-cols-13 gap-1 text-xs text-center text-slate-400"><span>Year</span>{Array.from({length:12},(_,i)=><span key={i}>{new Date(2020,i,1).toLocaleString('en',{month:'short'})}</span>)}</div>
      {years.map(y=><div key={y} className="mt-2 grid grid-cols-13 gap-1"><span className="grid place-items-center text-xs">{y}</span>{Array.from({length:12},(_,i)=>{const v=lookup.get(y+'-'+String(i+1).padStart(2,'0'));return <span key={i} title={v===undefined?'No records':money(v,d.currency)} className="grid h-12 place-items-center rounded-md text-[10px]" style={{background:v===undefined?'#0c1526':v<0?'rgba(251,113,133,'+(.15+.85*Math.abs(v)/max)+')':'rgba(99,102,241,'+(.15+.85*Math.abs(v)/max)+')'}}>{v===undefined?'—':money(v,undefined,true)}</span>})}</div>)}
    </div></div><p className="mt-3 text-xs text-slate-400">Darker cells mean lower absolute revenue. Red indicates negative revenue; dash means missing records.</p></section>
    <div className="grid gap-5 xl:grid-cols-2"><Ranking title="Market revenue" data={rows(d,'markets')} nameKey="market" currency={d.currency}/><Ranking title="Category revenue" data={rows(d,'categories')} nameKey="category" currency={d.currency}/></div>
    {discount.length>0?<><KPIs items={[{name:'Discount-profit correlation',value:number(d.discount_correlation),detail:'Correlation does not establish causation.'}]}/><CompareBars data={discount} x="discount_percent" value={hasProfit(d)?'profit':'revenue'} title={hasProfit(d)?'Profit by discount (%)':'Revenue by discount (%)'} currency={d.currency}/><DataTable title="Discount details" currency={d.currency} data={rows(d,'discounts')} filename="discount_analysis.csv"/></>:<p className={panel+' text-slate-400'}>Discount analysis unavailable: upload discount data to enable it.</p>}
  </Page>
}
