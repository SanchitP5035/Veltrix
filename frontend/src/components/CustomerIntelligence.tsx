import type { PageProps, Row } from './types'
import { Page, Hero, KPIs, Ranking, DataTable, rows, label, number, pct, panel, Truncation } from './shared'
export default function CustomerIntelligence({dataset:d}:PageProps){
  const customers:Row[]=rows(d,'customers').map(r=>({...r,name:label(r.customer_name??r.customer_id)+(r.customer_name&&r.customer_id?' · '+r.customer_id:'')}))
  if(!customers.length)return <p className={panel}>Customer information is unavailable.</p>
  const profit=d.kpis['Total Profit']!=null
  const top=[...customers].filter(r=>r.profit>0).sort((a,b)=>b.profit-a.profit)
  const loss=[...customers].filter(r=>r.profit<0).sort((a,b)=>a.profit-b.profit)
  const count=d.kpis['Total Customers']??d.group_counts.customers
  return <Page><Hero title="Understand your customers." subtitle="Compare spending, repeat purchasing and customer profitability." dataset={d}/>
    {d.kpis['Total Customers']==null&&<p className="text-xs text-amber-300">Customer groups use names or available identifiers; names may not uniquely identify people.</p>}
    <KPIs items={[{name:'Customer groups',value:number(count)},{name:'Repeat customer groups',value:number(d.repeat_customers)},{name:'Repeat group rate',value:d.repeat_customers!=null&&count&&d.group_counts.customers===count?pct(d.repeat_customers/count*100):'N/A'},{name:'Loss-making groups shown',value:profit?number(loss.length):'N/A'}]}/>
    <Truncation dataset={d} group="customers"/><Ranking data={customers} nameKey="name" title="Highest-revenue customers" currency={d.currency}/>{profit&&<div className="grid gap-5 xl:grid-cols-2"><Ranking data={top} nameKey="name" valueKey="profit" title="Most profitable customers" currency={d.currency}/><Ranking data={loss} nameKey="name" valueKey="profit" title="Loss-making customers" currency={d.currency}/></div>}<Ranking data={rows(d,'segments')} nameKey="segment" title="Customer segment revenue" currency={d.currency}/><DataTable title="Customer performance" data={customers.map(({name,...r})=>r)} currency={d.currency} filename="customers.csv"/><p className="text-xs text-slate-400">Repeat customers placed more than one distinct order in the reporting period. This is not a retention or loyalty guarantee.</p>
  </Page>
}
