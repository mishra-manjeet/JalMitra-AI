import {useRef,useState}from'react'
import {Camera,Upload,ScanLine}from'lucide-react'
import api from '../services/api'
export default function FieldMediaScan({field,t}){
 const [type,setType]=useState('soil');const [result,setResult]=useState(null);const [busy,setBusy]=useState(false);const input=useRef()
 async function scan(file){
  if(!file)return;setBusy(true);const form=new FormData();form.append('field_id',field.id);form.append('scan_type',type);form.append('file',file)
  try{const {data}=await api.post('/media/analyze',form,{headers:{'Content-Type':'multipart/form-data'}});setResult(data)}catch(e){setResult({insight:'Image scan unavailable. Please try another clear photo.'})}finally{setBusy(false)}
 }
 return <section className="panel scan-panel"><div className="panel-head"><h3>Field Photo Scan</h3><ScanLine/></div><div className="scan-tabs"><button className={type==='soil'?'active':''} onClick={()=>setType('soil')}>Soil</button><button className={type==='crop'?'active':''} onClick={()=>setType('crop')}>Crop Leaf</button></div><button className="upload-zone" onClick={()=>input.current.click()}><Camera/><span>{busy?'Scanning...':t.scan}</span><small>Soil or crop image</small></button><input ref={input} type="file" accept="image/*" capture="environment" hidden onChange={e=>scan(e.target.files[0])}/>{result&&<div className="scan-result"><strong>{result.soil_state||result.leaf_status||'Scan result'}</strong><p>{result.insight}</p>{result.estimated_moisture_percent!=null&&<small>Estimated moisture: {result.estimated_moisture_percent}%</small>}{result.stress_percent!=null&&<small>Leaf stress: {result.stress_percent}%</small>}</div>}</section>
}
