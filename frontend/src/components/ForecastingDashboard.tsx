import { useState } from 'react'
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts'
import type { PageProps } from './types'
import { Page, Hero, KPIs, DataTable, money, number, panel, tooltip, Select } from './shared'
export default function ForecastingDashboard({dataset:d}:PageProps){
  const [months,setMonths]=useState('6')
  const f=d.forecasting
  const predictions=(f?.forecast||[]).slice(0,Number(months))
  const history=f?.historical||[]
  const combined=[...history,...predictions]
  const m=f?.metrics
  return <Page><Hero title="Plan ahead with sales forecasting." subtitle="Trend and annual seasonality model trained on your historical data." dataset={d}/>
    {f?.error||!predictions.length?<p className={panel+' text-amber-200'}>{f?.error||'Forecast unavailable.'}</p>:<>
      <Select label="Forecast duration" value={months} onChange={setMonths} options={Array.from({length:10},(_,i)=>({value:String(i+3),label:(i+3)+' months'}))}/>
      <KPIs items={[{name:'Predicted total revenue',value:money(predictions.reduce((s,r)=>s+r.predicted_revenue,0),d.currency)},{name:'Historical months',value:number(history.length)},{name:'Holdout MAE',value:money(m?.MAE,d.currency)},{name:'R² score',value:m?.R2==null?'N/A':m.R2.toFixed(4)},{name:'Seasonal baseline MAE',value:money(m?.seasonal_baseline_MAE,d.currency)}]}/>
      <section className={panel}><h3 className="text-lg font-semibold">Actual and predicted revenue</h3><div className="mt-5 h-[340px]"><ResponsiveContainer width="100%" height="100%"><LineChart data={combined}><CartesianGrid stroke="#26354b" strokeDasharray="4 4"/><XAxis dataKey="month" tickFormatter={v=>String(v).slice(0,7)} stroke="#94a3b8" fontSize={10}/><YAxis tickFormatter={v=>money(v,undefined,true)} stroke="#94a3b8" fontSize={11}/><Tooltip contentStyle={tooltip} formatter={v=>money(v,d.currency)}/><Legend/><Line dataKey="revenue" name="Historical" stroke="#818cf8" strokeWidth={2} dot={false}/><Line dataKey="predicted_revenue" name="Forecast" stroke="#34d399" strokeDasharray="5 4" strokeWidth={3}/></LineChart></ResponsiveContainer></div></section>
      {m&&(m.R2<.5||m.MAE>m.seasonal_baseline_MAE)&&<p className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-4 text-sm text-amber-200">Model performance is limited or worse than the seasonal baseline. Do not rely on these estimates without further testing.</p>}
      {predictions.some(r=>r.predicted_revenue<0)&&<p className="text-sm text-amber-300">Some predicted values are negative. Investigate before use.</p>}
      <DataTable title="Monthly forecast" data={predictions} currency={d.currency} filename="revenue_forecast.csv"/>
      <p className="text-xs text-slate-400">Chronological 80/20 holdout. Forecasts start after the last recorded month. Check incomplete months and data coverage; predictions are estimates with no uncertainty intervals yet.</p>
    </>}
  </Page>
}
