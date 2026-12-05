import {useEffect,useState}from'react'
import {useNavigate}from'react-router-dom'
import {MapPin,Upload,Search,Sprout}from'lucide-react'
import api from '../services/api'
export default function Onboarding({t}){
 const [farmer,setFarmer]=useState({name:'',village:'',district:'Patna',state:'Bihar',language:'en',latitude:25.5941,longitude:85.1376})
 const [field,setField]=useState({name:'Main Field',land_area:1,land_unit:'acre',soil_type:'Loamy',crop_name:'Wheat',sowing_date:new Date().toISOString().slice(0,10),harvest_date:'',irrigation_method:'Flood'})
 const [gps,setGps]=useState('');const [error,setError]=useState('');const navigate=useNavigate()
 useEffect(()=>{document.title='Set up my farm – JalMitra AI'},[])
 async function locate(){
  if(!navigator.geolocation){setGps('Location not supported');return}
  navigator.geolocation.getCurrentPosition(async pos=>{
   const latitude=pos.coords.latitude,longitude=pos.coords.longitude
   setFarmer(f=>({...f,latitude,longitude}))
   setGps('GPS location detected')
   try{const r=await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${latitude}&lon=${longitude}`);const j=await r.json();setFarmer(f=>({...f,village:j.address?.village||j.address?.town||f.village,district:j.address?.county?.replace(' District','')||f.district}))}catch{setGps('GPS detected; reverse location unavailable')}
  },()=>setGps('Location permission denied. Choose district below.'),{enableHighAccuracy:true,timeout:10000})
 }
 async function submit(e){e.preventDefault();setError('')
  try{const f=await api.post('/farmers',{...farmer,name:farmer.name||'Ramesh Kumar'});await api.post(`/farmers/${f.data.id}/fields`,{...field,latitude:farmer.latitude,longitude:farmer.longitude});localStorage.setItem('jalmitra:farmerId',String(f.data.id));navigate('/')}catch{setError('Could not save farm. Please check all required fields.')}}
 return <div className="onboarding"><div className="onboarding-copy"><div className="brand"><span>JM</span><div><strong>{t.app}</strong><small>Smart Irrigation</small></div></div><Sprout/><h1>खेती के लिए सही सिंचाई का फैसला</h1><p>Live weather, crop calendar and AI guidance in simple language.</p></div><form onSubmit={submit} className="onboarding-form"><h2>{t.setup}</h2><div className="form-grid"><label>Farmer name *<input required value={farmer.name} onChange={e=>setFarmer({...farmer,name:e.target.value})}/></label><label>Village<input value={farmer.village} onChange={e=>setFarmer({...farmer,village:e.target.value})}/></label><label>District<select value={farmer.district} onChange={e=>setFarmer({...farmer,district:e.target.value})}>{['Patna','Gaya','Nalanda','Muzaffarpur','Bhagalpur','Darbhanga','Vaishali','Other'].map(x=><option key={x}>{x}</option>)}</select></label><label>Language<select value={farmer.language} onChange={e=>setFarmer({...farmer,language:e.target.value})}><option value="hi">हिन्दी</option><option value="en">English</option></select></label></div><button type="button" className="gps" onClick={locate}><MapPin/> Auto-Detect Farm Location (GPS)</button>{gps&&<small className="gps-status">{gps}</small>}<div className="form-grid"><label>Crop<select value={field.crop_name} onChange={e=>setField({...field,crop_name:e.target.value})}>{['Wheat','Rice','Maize','Potato','Mustard','Sugarcane'].map(x=><option key={x}>{x}</option>)}</select></label><label>Sowing date<input type="date" required value={field.sowing_date} onChange={e=>setField({...field,sowing_date:e.target.value})}/></label><label>Land area<input type="number" min=".1" step=".1" value={field.land_area} onChange={e=>setField({...field,land_area:Number(e.target.value)})}/></label><label>Soil type<select value={field.soil_type} onChange={e=>setField({...field,soil_type:e.target.value})}>{['Sandy','Clay','Loamy','Silty','Other'].map(x=><option key={x}>{x}</option>)}</select></label></div><button className="photo"><Upload/> Soil / crop photo can be added after setup</button>{error&&<p className="error">{error}</p>}<button className="primary" type="submit"><Search/> Create farm dashboard</button></form></div>
}
