import {LayoutDashboard,Map,Languages,Bell,Settings}from'lucide-react'
import {Link}from'react-router-dom'
export default function Navbar({t,lang,setLang,onPanel}){
 return <aside className="sidebar"><div className="brand"><span>JM</span><div><strong>{t.app}</strong><small>Smart Irrigation</small></div></div><nav><Link className="active" to="/"><LayoutDashboard/> {t.dashboard}</Link><Link to="/setup"><Map/> {t.myFarm}</Link><button onClick={()=>onPanel('alerts')}><Bell/> {t.alerts}</button><button onClick={()=>onPanel('settings')}><Settings/> {t.settings}</button></nav><button className="language" onClick={()=>setLang(lang==='hi'?'en':'hi')}><Languages/> {lang==='hi'?'English':'हिन्दी'}</button></aside>
}
