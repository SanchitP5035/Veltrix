import { useEffect, useMemo, useState } from 'react'
import type { PageProps, Row } from './types'
import { apiFetch } from './types'
import { Page, Hero, KPIs, Ranking, DataTable, rows, label, money, number, pct, Select, panel, Truncation } from './shared'
type Geometry={type:string;coordinates?:any;geometries?:Geometry[]}
type Feature={properties:Record<string,unknown>;geometry:Geometry}
const aliases:Record<string,string[]>={'United States':['United States of America'],'Czech Republic':['Czechia','Czech Republic'],'Democratic Republic of the Congo':['Democratic Republic of the Congo','Democratic Republic of Congo'],'Republic of the Congo':['Republic of the Congo','Congo'],'Myanmar (Burma)':['Myanmar'],'Swaziland':['Eswatini','Swaziland'],"Cote d'Ivoire":['Ivory Coast',"Côte d’Ivoire","Côte d'Ivoire"],'Macedonia':['North Macedonia','Macedonia'],'United Republic of Tanzania':['Tanzania'],'Russian Federation':['Russia'],'Viet Nam':['Vietnam']}
function geometryPath(g:Geometry):string{
  if(g.type==='GeometryCollection')return (g.geometries||[]).map(geometryPath).join(' ')
  const polygons=g.type==='Polygon'?[g.coordinates]:g.type==='MultiPolygon'?g.coordinates:[]
  return polygons.map((poly:number[][][])=>poly.map(ring=>ring.map((point,i)=> (i?'L':'M')+((point[0]+180)*2.5).toFixed(2)+' '+((90-point[1])*2.5).toFixed(2)).join(' ')+' Z').join(' ')).join(' ')
}
function WorldMap({countries,metric,selected,onSelect,currency}:{countries:Row[];metric:string;selected:string;onSelect:(s:string)=>void;currency?:string}){
  const [features,setFeatures]=useState<Feature[]>([])
  const [state,setState]=useState('Loading local map…')
  useEffect(()=>{let live=true;apiFetch('/map').then(r=>r.json()).then(d=>{if(live){setFeatures(Array.isArray(d.features)?d.features:[]);setState('')}}).catch(()=>{if(live)setState('Local boundary map unavailable. Country charts and drill-down remain available.')});return()=>{live=false}},[])
  const shapes=useMemo(()=>features.flatMap(f=>{const p=f.properties||{};const name=p.country??p.name??p.ADMIN??p.NAME??p.NAME_EN??p.admin??p.Country;return typeof name==='string'&&f.geometry?[{name,path:geometryPath(f.geometry)}]:[]}),[features])
  const lookup=useMemo(()=>{const map=new Map<string,Row>();countries.forEach(r=>{const n=String(r.country);[n,...(aliases[n]||[])].forEach(a=>map.set(a.toLowerCase(),r))});return map},[countries])
  const max=Math.max(1,...countries.map(r=>Math.abs(Number(r[metric]??0))))
  return <section className={panel}><h3 className="text-lg font-semibold">Worldwide performance</h3>
    {state||!shapes.length?<p className="py-12 text-center text-sm text-slate-400">{state||'No recognizable country names in the local map file.'}</p>:<><div className="mt-4 overflow-x-auto"><svg role="img" aria-label="Interactive country revenue map" viewBox="0 0 900 450" className="w-full min-w-[480px] rounded-xl bg-[#0c1526]">{shapes.map(({name,path})=>{const r=lookup.get(name.toLowerCase()),v=r?.[metric];const intensity=v==null?0:Math.min(1,Math.abs(Number(v))/max);const fill=v==null?'#344156':Number(v)<0?'rgba(251,113,133,'+(.3+.7*intensity)+')':'rgba(99,102,241,'+(.35+.65*intensity)+')';return <path key={name} d={path} fill={fill} fillRule="evenodd" stroke={r?.country===selected?'#facc15':'#64748b'} strokeWidth={r?.country===selected?1.8:.35} style={{cursor:r?'pointer':'default'}} onClick={()=>r&&onSelect(String(r.country))}><title>{name}: {v==null?'No matched data':metric==='profit_margin'?pct(v):metric==='orders'?number(v):money(v,currency)}</title></path>})}</svg></div><p className="mt-3 text-xs leading-5 text-slate-400">Local India-view boundary dataset; other boundaries from Natural Earth. Grey = no matched data. Select a country on the map or below. Some small territories may not be represented. The map is not included for public redistribution.</p></>}
  </section>
}
export default function GeographicalIntelligence({dataset:d}:PageProps){
  const countries=rows(d,'countries')
  const [country,setCountry]=useState('')
  const [state,setState]=useState('')
  const [metric,setMetric]=useState('revenue')
  if(!countries.length)return <p className={panel+' text-slate-400'}>Country information is unavailable in this dataset.</p>
  const choices=countries.filter(r=>r.country!=null).map(r=>String(r.country))
  const selected=choices.includes(country)?country:choices[0]||''
  const states=rows(d,'states').filter(r=>String(r.country)===selected)
  const selectedState=states.some(r=>String(r.state)===state)?state:''
  const cities=rows(d,'cities').filter(r=>String(r.country)===selected&&(!selectedState||String(r.state)===selectedState))
  const best=[...countries].filter(r=>r[metric]!=null).sort((a,b)=>Number(b[metric])-Number(a[metric]))
  const losses=[...countries].filter(r=>r.profit<0).sort((a,b)=>a.profit-b.profit)
  const current=countries.find(r=>String(r.country)===selected)
  return <Page><Hero title="Explore your global markets." subtitle="Compare countries, states and cities using your connected business records." dataset={d}/><KPIs items={[{name:'Countries covered',value:number(d.kpis['Total Countries'])},{name:'Leading country by revenue',value:label(countries[0].country)},{name:'Loss-making countries',value:d.kpis['Total Profit']==null?'N/A':number(losses.length)}]}/>
    <Select label="Map performance metric" value={metric} onChange={setMetric} options={['revenue','profit','profit_margin','orders'].filter(k=>countries.some(r=>r[k]!=null)).map(k=>({value:k,label:k.replace(/_/g,' ')}))}/>
    <WorldMap countries={countries} metric={metric} selected={selected} onSelect={v=>{setCountry(v);setState('')}} currency={d.currency}/>
    <div className="grid gap-5 xl:grid-cols-2"><Ranking data={best} nameKey="country" valueKey={metric} currency={d.currency} title="Top countries"/><Ranking data={losses} nameKey="country" valueKey="profit" currency={d.currency} title="Loss-making countries"/></div>
    <DataTable title="Country performance" data={countries} currency={d.currency} filename="country_performance.csv"/>
    <section className={panel}><h3 className="text-lg font-semibold">Geographical drill-down</h3><div className="mt-4 grid gap-3 sm:grid-cols-2"><Select label="Country" value={selected} onChange={v=>{setCountry(v);setState('')}} options={choices.slice().sort().map(v=>({value:v,label:v}))}/><Select label="State / province" value={selectedState} onChange={setState} options={[{value:'',label:'All states'},...states.filter(r=>r.state!=null).map(r=>({value:String(r.state),label:String(r.state)}))]}/></div><p className="mt-4 text-sm text-slate-300">{selected}: {money(current?.revenue,d.currency)} revenue</p></section>
    <Truncation dataset={d} group="states"/><Ranking title={'State performance · '+selected} data={states} nameKey="state" currency={d.currency}/><DataTable title="State details" data={states} currency={d.currency}/>
    <Truncation dataset={d} group="cities"/><Ranking title="City performance" data={cities.map(r=>({...r,location:label(r.city)+(r.state?', '+r.state:'')}))} nameKey="location" currency={d.currency}/><DataTable title="City details" data={cities} currency={d.currency}/>
  </Page>
}
