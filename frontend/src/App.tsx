import { useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { LayoutDashboard, Database, ChartNoAxesCombined, Globe2, Package, Users, Truck, TrendingUp, Sparkles, FileText, PanelLeftClose, PanelLeftOpen, ChevronRight, Menu, X, Trash2 } from 'lucide-react'
import ExecutiveDashboard from './components/ExecutiveDashboard'
import ImportBusinessData from './components/ImportBusinessData'
import SalesAnalytics from './components/SalesAnalytics'
import GeographicalIntelligence from './components/GeographicalIntelligence'
import ProductIntelligence from './components/ProductIntelligence'
import CustomerIntelligence from './components/CustomerIntelligence'
import LogisticsIntelligence from './components/LogisticsIntelligence'
import ForecastingDashboard from './components/ForecastingDashboard'
import InsightsDashboard from './components/InsightsDashboard'
import ReportsDashboard from './components/ReportsDashboard'
import type { DatasetResponse, Source } from './components/types'
import { Empty } from './components/shared'

const navigation=[
  {title:'WORKSPACE',items:[{name:'Executive Dashboard',icon:LayoutDashboard},{name:'Import Business Data',icon:Database}]},
  {title:'INTELLIGENCE',items:[{name:'Sales Analytics',icon:ChartNoAxesCombined},{name:'Geographical Intelligence',icon:Globe2},{name:'Product Intelligence',icon:Package},{name:'Customer Intelligence',icon:Users},{name:'Logistics Intelligence',icon:Truck}]},
  {title:'STRATEGY',items:[{name:'Sales Forecasting',icon:TrendingUp},{name:'Smart Business Insights',icon:Sparkles},{name:'Reports',icon:FileText}]}
]

export default function App(){
  const [active,setActive]=useState('Executive Dashboard')
  const [collapsed,setCollapsed]=useState(false)
  const [mobile,setMobile]=useState(false)
  const [connected,setConnected]=useState<{data:DatasetResponse;source:Source}|null>(null)
  const navigate=(name:string)=>{setActive(name);setMobile(false)}
  const dataset=connected?.data??null
  function page(){
    if(active==='Import Business Data')return <ImportBusinessData connected={dataset} onDataLoaded={(data,source)=>setConnected({data,source})} onViewDashboard={()=>navigate('Executive Dashboard')}/>
    if(!dataset||!connected)return <Empty text="Connect a company spreadsheet or load the Global Superstore demo to begin." action={()=>navigate('Import Business Data')}/>
    switch(active){
      case 'Executive Dashboard':return <ExecutiveDashboard dataset={dataset} onNavigate={navigate}/>
      case 'Sales Analytics':return <SalesAnalytics dataset={dataset}/>
      case 'Geographical Intelligence':return <GeographicalIntelligence dataset={dataset}/>
      case 'Product Intelligence':return <ProductIntelligence dataset={dataset}/>
      case 'Customer Intelligence':return <CustomerIntelligence dataset={dataset}/>
      case 'Logistics Intelligence':return <LogisticsIntelligence dataset={dataset}/>
      case 'Sales Forecasting':return <ForecastingDashboard dataset={dataset}/>
      case 'Smart Business Insights':return <InsightsDashboard dataset={dataset}/>
      case 'Reports':return <ReportsDashboard dataset={dataset} source={connected.source}/>
      default:return <Empty text="Select a module from the sidebar."/>
    }
  }
  return <div className="min-h-screen bg-[#080f1e] text-slate-100">
    {mobile&&<button aria-label="Close navigation overlay" className="fixed inset-0 z-40 bg-black/60 md:hidden" onClick={()=>setMobile(false)}/>}
    <aside className={`fixed left-0 top-0 z-50 flex h-screen flex-col border-r border-white/5 bg-[#0c1526] transition-all duration-300 w-72 ${collapsed?'md:w-20':'md:w-72'} ${mobile?'translate-x-0':'-translate-x-full'} md:translate-x-0`}>
      <div className="flex h-24 shrink-0 items-center gap-3 px-5">
        <div className="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-gradient-to-br from-indigo-500 to-cyan-500 shadow-lg shadow-indigo-500/20">
          <svg viewBox="0 0 100 100" className="h-7 w-7" aria-hidden="true"><path d="M8 17 H30 L50 57 L70 17 H92 L50 90Z" fill="white"/><path d="M39 17 H61 L50 40Z" fill="white" opacity=".6"/></svg>
        </div><div className={collapsed?'md:hidden':''}><h1 className="text-2xl font-bold tracking-tight">Vel<span className="text-indigo-400">trix</span></h1><p className="text-[9px] tracking-[.18em] text-slate-400">BUSINESS INTELLIGENCE</p></div>
        <button aria-label="Close navigation" className="ml-auto md:hidden" onClick={()=>setMobile(false)}><X size={21}/></button>
      </div>
      <nav className="flex-1 overflow-y-auto px-3">{navigation.map(group=><div key={group.title} className="mb-7"><p className={'mb-3 px-3 text-[10px] font-semibold tracking-[.18em] text-slate-500 '+(collapsed?'md:hidden':'')}>{group.title}</p><div className="space-y-1">{group.items.map(item=>{const Icon=item.icon;const selected=item.name===active;return <button key={item.name} title={item.name} aria-current={selected?'page':undefined} onClick={()=>navigate(item.name)} className={`relative flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-[13px] transition ${selected?'bg-indigo-500/15 text-indigo-300':'text-slate-400 hover:bg-white/5 hover:text-white'} ${collapsed?'md:justify-center':''}`}>{selected&&<motion.span layoutId="activeNavigation" className="absolute left-0 h-6 w-[3px] rounded-full bg-indigo-400"/>}<Icon size={19} className="shrink-0"/><span className={collapsed?'md:hidden':''}>{item.name}</span></button>})}</div></div>)}</nav>
      <div className="border-t border-white/5 p-4"><div className={'rounded-xl border border-indigo-500/15 bg-indigo-500/5 p-3 '+(collapsed?'md:hidden':'')}><div className="flex items-center gap-2"><span className={'h-2 w-2 rounded-full '+(dataset?'bg-emerald-400':'bg-amber-400')}/><span className="text-xs font-medium text-indigo-200">{dataset?'Dataset connected':'No dataset connected'}</span></div><p className="mt-2 break-all text-[11px] leading-5 text-slate-400">{dataset?dataset.dataset_name+' · '+dataset.rows.toLocaleString()+' records':'Import a spreadsheet to begin.'}</p><button onClick={()=>navigate('Import Business Data')} className="mt-3 w-full rounded-lg border border-indigo-500/20 bg-indigo-500/10 py-2 text-xs text-indigo-200 hover:bg-indigo-500/20">{dataset?'Change dataset':'Connect your data'}</button>{dataset&&<button onClick={()=>{setConnected(null);navigate('Executive Dashboard')}} className="mt-2 flex w-full items-center justify-center gap-2 rounded-lg py-2 text-xs text-slate-400 hover:text-rose-300"><Trash2 size={13}/>Clear dataset</button>}</div><button aria-label={collapsed?'Expand sidebar':'Collapse sidebar'} onClick={()=>setCollapsed(!collapsed)} className="mt-3 hidden w-full items-center justify-center gap-2 rounded-lg p-2 text-slate-400 hover:bg-white/5 md:flex">{collapsed?<PanelLeftOpen size={19}/>:<PanelLeftClose size={19}/>} {!collapsed&&<span className="text-xs">Collapse sidebar</span>}</button></div>
    </aside>
    <div className={'min-w-0 transition-all duration-300 '+(collapsed?'md:ml-20':'md:ml-72')}>
      <header className="sticky top-0 z-30 flex h-20 items-center justify-between gap-3 border-b border-white/5 bg-[#080f1e]/95 px-5 backdrop-blur-xl lg:px-8"><div className="flex min-w-0 items-center gap-3"><button aria-label="Open navigation" className="md:hidden" onClick={()=>setMobile(true)}><Menu size={22}/></button><span className="hidden text-sm text-slate-400 sm:block">Workspace</span><ChevronRight size={15} className="hidden text-slate-500 sm:block"/><span className="truncate text-sm font-medium">{active}</span></div><div className="flex items-center gap-3"><span className="hidden text-xs text-slate-400 sm:block">{connected?.source.demo?'Demo data':dataset?'Company data':'Local prototype'}</span><div className="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-gradient-to-br from-indigo-500 to-cyan-500 text-xs font-semibold">V</div></div></header>
      <main className="min-w-0 p-5 lg:p-8"><div className="mb-6"><h2 className="text-3xl font-bold tracking-tight">{active}</h2><p className="mt-2 text-sm text-slate-400">Intelligence that drives growth.</p></div><AnimatePresence mode="wait"><motion.div key={active} initial={{opacity:0,y:6}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-4}} transition={{duration:.15}}>{page()}</motion.div></AnimatePresence><footer className="mt-8 flex flex-wrap justify-between gap-2 border-t border-white/5 py-5 text-xs text-slate-500"><span>VELTRIX · Business Intelligence Platform</span><span>Prototype · Use non-confidential data</span></footer></main>
    </div>
  </div>
}
