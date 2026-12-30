import type { PageProps, Row } from './types'
import { Page, Hero, KPIs, Ranking, DataTable, rows, label, number, money, panel, Truncation } from './shared'
export default function ProductIntelligence({dataset:d}:PageProps){
  const products:Row[]=rows(d,'products').map(r=>({...r,name:label(r.product_name??r.product_id)+(r.product_id&&r.product_name?' · '+r.product_id:'')}))
  if(!products.length)return <p className={panel}>Product information is unavailable.</p>
  const profit=d.kpis['Total Profit']!=null
  const top=[...products].filter(r=>r.profit>0).sort((a,b)=>b.profit-a.profit)
  const loss=[...products].filter(r=>r.profit<0).sort((a,b)=>a.profit-b.profit)
  return <Page><Hero title="Know what drives product performance." subtitle="Find leading products and investigate loss-making inventory." dataset={d}/><KPIs items={[{name:'Product groups',value:number(d.group_counts.products)},{name:'Revenue',value:money(d.kpis['Total Revenue'],d.currency)},{name:'Profitable groups shown',value:profit?number(top.length):'N/A'},{name:'Loss-making groups shown',value:profit?number(loss.length):'N/A'}]}/><Truncation dataset={d} group="products"/><Ranking data={products} nameKey="name" title="Top products by revenue" currency={d.currency}/>{profit&&<div className="grid gap-5 xl:grid-cols-2"><Ranking data={top} nameKey="name" valueKey="profit" title="Most profitable products" currency={d.currency}/><Ranking data={loss} nameKey="name" valueKey="profit" title="Loss-making products" currency={d.currency}/></div>}<Ranking data={rows(d,'subcategories')} nameKey="sub_category" title="Subcategory performance" currency={d.currency}/><DataTable title="Product search and performance" data={products.map(({name,...r})=>r)} currency={d.currency} filename="products.csv"/></Page>
}
