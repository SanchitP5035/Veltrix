import type { PageProps } from './types'
import { Page, Hero, KPIs, CompareBars, DataTable, rows, number, money, pct, panel } from './shared'
export default function LogisticsIntelligence({dataset:d}:PageProps){
  const shipping=rows(d,'shipping'),priority=rows(d,'priorities'),dispatch=rows(d,'dispatch'),k=d.kpis
  if(!shipping.length&&!priority.length&&!dispatch.length&&k['Total Shipping Cost']==null)return <div className={panel}><h3 className="text-lg font-semibold">Logistics data is unavailable</h3><p className="mt-3 text-slate-400 text-sm">Include one or more of Shipping Date, Shipping Method, Shipping Cost or Order Priority to unlock this module. These fields are optional.</p></div>
  const cost=k['Total Shipping Cost'],rev=k['Total Revenue'],orders=k['Total Orders']
  return <Page><Hero title="Optimize logistics decisions." subtitle="Compare shipping expenditure, dispatch speed and urgency." dataset={d}/><KPIs items={[{name:'Total shipping cost',value:money(cost,d.currency)},{name:'Shipping cost / revenue',value:cost!=null&&rev!=null&&rev>0?pct(cost/rev*100):'N/A'},{name:'Shipping cost per order',value:cost!=null&&orders&&orders>0?money(cost/orders,d.currency):'N/A'},{name:'Average dispatch days',value:number(k['Average Dispatch Days'])}]}/>
    {shipping.length>0&&<><div className="grid gap-5 xl:grid-cols-2">{shipping.some(r=>r.shipping_cost!=null)&&<CompareBars data={shipping} x="ship_mode" value="shipping_cost" currency={d.currency} title="Cost by shipping method"/>}{shipping.some(r=>r.average_dispatch_days!=null)&&<CompareBars data={shipping} x="ship_mode" value="average_dispatch_days" title="Average dispatch time (days)"/>}</div><DataTable title="Shipping method performance" data={shipping} currency={d.currency} filename="shipping.csv"/></>}
    {dispatch.length>0&&<CompareBars data={dispatch} x="shipping_days" value="records" title="Dispatch time distribution (records)"/>}
    {priority.length>0&&<DataTable title="Order priority analysis" data={priority} currency={d.currency} filename="order_priority.csv"/>}
    <p className="text-xs text-slate-400">Dispatch time is order date to shipping date, not delivery time. Averages are per sales record.</p>
  </Page>
}
