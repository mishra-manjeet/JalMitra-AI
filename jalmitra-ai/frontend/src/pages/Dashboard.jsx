import {useEffect,useState}from'react'
import {Bell,RefreshCw,MapPin,IndianRupee,Droplets,CloudRain}from'lucide-react'
import {LineChart,Line,XAxis,YAxis,Tooltip,ResponsiveContainer}from'recharts'
import api from '../services/api'
import {cache,readCache}from'../utils/offlineCache'
import Navbar from '../components/Navbar'
import WeatherCards from '../components/WeatherCards'
import IrrigationHero from '../components/IrrigationHero'
import CropTimeline from '../components/CropTimeline'
import FieldMediaScan from '../components/FieldMediaScan'
import NotificationBell from '../components/NotificationBell'

export default function Dashboard({lang,setLang,t}){
 const [data,setData]=useState(()=>readCache('dashboard'))
 const [offline,setOffline]=useState(false);const [fieldIndex,setFieldIndex]=useState(0);const [loading,setLoading]=useState(!data);const [panel,setPanel]=useState(false);const [demo,setDemo]=useState('')
 useEffect(()=>{document.title='Farmer Dashboard – JalMitra AI';load()},[])
 async function load(scenario=''){
  const id=localStorage.getItem('jalmitra:farmerId')||'1';setLoading(true)
  try{const url=scenario?`/dashboard/${id}/simulate`:(`/dashboard/${id}${demo?`?scenario=${demo}`:''}`);const res=scenario?(await api.post(url,{scenario})):await api.get(url);setData(res.data);cache('dashboard',res.data);setOffline(false)}catch{if(data)setOffline(true);else setOffline(true)}finally{setLoading(false)}
 }
 async function toggle(stage){const field=data.fields[fieldIndex];const found=field.activities.find(x=>x.start_date===stage.start_date);await api.patch(`/fields/${field.id}/activities`,{activity_date:stage.start_date,completed:!(found?.completed||false)});load()}
 async function changeDemo(value){setDemo(value);if(value)load(value);else load()}
 if(loading&&!data)return <div className="loading">Loading JalMitra…</div>
 if(!data)return <div className="loading">JalMitra is starting…</div>
 const field=data.fields[fieldIndex]||data.fields[0];const chart=(field.weather.daily||[]).map(d=>({name:d.date?.slice(5)||d.date,rain:d.rain_probability||0}))
 return <div className="app-shell"><Navbar t={t} lang={lang} setLang={setLang} onPanel={()=>setPanel(true)}/><main><header><div><p className="eyebrow">{t.today}, {new Date().toLocaleDateString(lang==='hi'?'hi-IN':'en-IN',{day:'numeric',month:'short',year:'numeric'})}</p><h1>{t.namaste}, {data.farmer.name}</h1><div className="location"><MapPin/> {data.farmer.village}, {data.farmer.district}</div></div><div className="header-actions"><span className={`mode ${offline?'offline':''}`}>{offline?`● ${t.offline}`:`● ${t.online}`}</span><button onClick={()=>load(demo)}><RefreshCw/> {t.refresh}</button><button className="bell" onClick={()=>setPanel(true)}><Bell/></button></div></header><div className="field-tabs">{data.fields.map((f,i)=><button key={f.id} className={i===fieldIndex?'active':''} onClick={()=>setFieldIndex(i)}><strong>{f.crop_name}</strong><small>{f.name}</small></button>)}</div><WeatherCards weather={field.weather} t={t}/><IrrigationHero decision={field.irrigation} t={t}/><div className="dashboard-grid"><section className="panel crop-status"><div className="panel-head"><h3>Crop status</h3><span>{field.crop_name}</span></div><div className="crop-ring"><Droplets/></div><div className="crop-stats"><div><small>Growth stage</small><strong>{field.calendar.current_stage}</strong></div><div><small>Days after sowing</small><strong>{field.calendar.days_after_sowing} days</strong></div></div></section><section className="panel chart-panel"><div className="panel-head"><h3>7-day rainfall</h3><CloudRain/></div>{chart.length?<ResponsiveContainer width="100%" height={190}><LineChart data={chart}><XAxis dataKey="name"/><YAxis/><Tooltip/><Line type="monotone" dataKey="rain" stroke="#16A34A" strokeWidth={3}/></LineChart></ResponsiveContainer>:<div className="empty-chart">Live forecast unavailable</div>}</section><CropTimeline calendar={field.calendar} activities={field.activities} onToggle={toggle} t={t}/><FieldMediaScan field={field} t={t}/><section className="panel savings"><div className="panel-head"><h3>Water & money saved</h3><IndianRupee/></div><div className="saving"><Droplets/><div><small>{t.waterSaved}</small><strong>{field.irrigation.water_saved_liters} L</strong></div></div><div className="saving"><IndianRupee/><div><small>{t.moneySaved}</small><strong>₹{field.irrigation.money_saved_inr}</strong></div></div><small className="ml-tag">{field.irrigation.experimental_tag}</small></section></div><section className="simulator"><span>{t.demo}</span><button className={demo==='heavy'?'active':''} onClick={()=>changeDemo(demo==='heavy'?'':'heavy')}>Heavy rain 96%</button><button className={demo==='dry'?'active':''} onClick={()=>changeDemo(demo==='dry'?'':'dry')}>Dry 8%</button><button className={demo==='rain'?'active':''} onClick={()=>changeDemo(demo==='rain'?'':'rain')}>Rain 72%</button></section></main><NotificationBell open={panel} setOpen={setPanel} field={field} t={t}/></div>
}
