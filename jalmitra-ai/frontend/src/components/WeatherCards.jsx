import {Thermometer,Droplets,CloudRain,Wind}from'lucide-react'
export default function WeatherCards({weather,t}){
 const cards=[{icon:Thermometer,label:t.temperature,value:weather?.temperature==null?'--':`${weather.temperature}°C`},{icon:Droplets,label:t.humidity,value:weather?.humidity==null?'--':`${weather.humidity}%`},{icon:CloudRain,label:t.rain,value:weather?.rain_probability==null?'--':`${weather.rain_probability}%`},{icon:Wind,label:'Wind',value:weather?.wind_speed==null?'--':`${weather.wind_speed} km/h`}]
 return <div className="weather-grid">{cards.map(({icon:I,label,value})=> <div className="weather-card" key={label}><I/><div><small>{label}</small><strong>{value}</strong></div></div>)}</div>
}
