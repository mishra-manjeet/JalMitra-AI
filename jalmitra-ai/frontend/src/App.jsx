import {useEffect,useState}from'react'
import {Routes,Route}from'react-router-dom'
import {dictionary}from'./utils/i18n'
import Dashboard from './pages/Dashboard'
import Onboarding from './pages/Onboarding'
export default function App(){
 const [lang,setLang]=useState(()=>localStorage.getItem('jalmitra:lang')||'hi')
 useEffect(()=>localStorage.setItem('jalmitra:lang',lang),[lang])
 const t=dictionary[lang]
 return <Routes><Route path="/" element={<Dashboard lang={lang} setLang={setLang} t={t}/>}/><Route path="/setup" element={<Onboarding t={t}/>}/></Routes>
}
