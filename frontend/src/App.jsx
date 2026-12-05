import { useEffect, useState } from 'react'
import { Routes, Route, Link, useNavigate } from 'react-router-dom'
import { CloudRain, Droplets, LayoutDashboard, MapPin, Sprout, UserPlus, Bell, Settings, WifiOff, CheckCircle2, User, CalendarDays, CloudSun, BrainCircuit, Gauge, RefreshCw, X, Languages } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import { farmerApi } from './services/api'

const initial = {
  farmer_name: '', village: '', district: '', state: 'Bihar', language: 'English',
  latitude: 25.5941, longitude: 85.1376, land_area: 1, land_unit: 'Acre',
  soil_type: 'Loamy', crop_name: 'Wheat', sowing_date: '2026-12-01',
  harvest_date: '2027-03-20', irrigation_method: 'Flood Irrigation', last_irrigation: '',
}

function Shell({ children, page, onPanel }) {
  return <div className="app-shell">
    <aside className="sidebar">
      <div className="brand"><span className="brand-mark"><Sprout size={23}/></span><div><strong>JalMitra</strong><small>AI Irrigation</small></div></div>
      <nav>
        <Link className={page === 'dashboard' ? 'active' : ''} to="/"><LayoutDashboard size={19}/>Dashboard</Link>
        <Link className={page === 'setup' ? 'active' : ''} to="/setup"><UserPlus size={19}/>My Farm</Link>
        <button onClick={() => onPanel?.('alerts')}><Bell size={19}/>Alerts</button>
        <button onClick={() => onPanel?.('settings')}><Settings size={19}/>Settings</button>
      </nav>
      <div className="online"><span></span> System online</div>
    </aside>
    <main>{children}</main>
  </div>
}

function Setup() {
  const [form, setForm] = useState(initial)
  const [error, setError] = useState('')
  const navigate = useNavigate()
  useEffect(() => {
    document.title = 'Set Up My Farm – JalMitra AI'
    const id = localStorage.getItem('jalmitra_farmer')
    if (id) {
      farmerApi.get().then(farmers => {
        const farmer = farmers.find(item => String(item.id) === String(id))
        if (farmer) setForm({
          ...initial,
          ...Object.fromEntries(Object.entries(farmer).filter(([key]) => key !== 'id')),
        })
      }).catch(() => {})
    }
  }, [])
  const update = (key) => (event) => setForm({ ...form, [key]: event.target.value })
  async function save(event) {
    event.preventDefault()
    setError('')
    try {
      const payload = { ...form, land_area: Number(form.land_area), latitude: Number(form.latitude), longitude: Number(form.longitude) }
      const id = localStorage.getItem('jalmitra_farmer')
      if (id) {
        await farmerApi.update(id, payload)
        localStorage.removeItem('jalmitra_dashboard_cache')
      } else {
        const result = await farmerApi.save(payload)
        localStorage.setItem('jalmitra_farmer', result.id)
      }
      navigate('/')
    } catch (e) { setError('Could not save farm. Please check the details.') }
  }
  return <Shell page="setup"><div className="page-head"><div><p className="eyebrow">FARM PROFILE</p><h1>Add your farm</h1></div></div>
    <form className="form-card" onSubmit={save}>
      <section><h2>Farmer details</h2><div className="form-grid">
        <label>Farmer name<input value={form.farmer_name} onChange={update('farmer_name')} required placeholder="Your name"/></label>
        <label>Village<input value={form.village} onChange={update('village')} required placeholder="Village"/></label>
        <label>District<input value={form.district} onChange={update('district')} required placeholder="District"/></label>
        <label>State<select value={form.state} onChange={update('state')}><option>Bihar</option><option>Jharkhand</option><option>Uttar Pradesh</option></select></label>
      </div></section>
      <section><h2>Field details</h2><div className="form-grid">
        <label>Latitude<input type="number" step="0.0001" value={form.latitude} onChange={update('latitude')}/></label>
        <label>Longitude<input type="number" step="0.0001" value={form.longitude} onChange={update('longitude')}/></label>
        <label>Land area<input type="number" step="0.1" value={form.land_area} onChange={update('land_area')}/></label>
        <label>Unit<select value={form.land_unit} onChange={update('land_unit')}><option>Acre</option><option>Hectare</option></select></label>
        <label>Soil type<select value={form.soil_type} onChange={update('soil_type')}><option>Sandy</option><option>Clay</option><option>Loamy</option><option>Silty</option><option>Other</option></select></label>
        <label>Irrigation method<select value={form.irrigation_method} onChange={update('irrigation_method')}><option>Flood Irrigation</option><option>Drip Irrigation</option><option>Sprinkler</option><option>Other</option></select></label>
      </div></section>
      <section><h2>Crop details</h2><div className="form-grid">
        <label>Crop<select value={form.crop_name} onChange={update('crop_name')}>{['Rice','Wheat','Maize','Potato','Mustard','Sugarcane','Other'].map(x => <option key={x}>{x}</option>)}</select></label>
        <label>Sowing date<input type="date" value={form.sowing_date} onChange={update('sowing_date')} required/></label>
        <label>Expected harvest<input type="date" value={form.harvest_date} onChange={update('harvest_date')}/></label>
        <label>Last irrigation<input type="date" value={form.last_irrigation} onChange={update('last_irrigation')}/></label>
      </div></section>
      {error && <p className="error">{error}</p>}
      <button className="primary" type="submit">Save farm & view dashboard</button>
    </form>
  </Shell>
}

function Dashboard() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [panel, setPanel] = useState(null)
  const [refreshing, setRefreshing] = useState(false)
  const navigate = useNavigate()
  async function loadDashboard(showRefresh = false) {
    let id = localStorage.getItem('jalmitra_farmer')
    if (showRefresh) setRefreshing(true)
    try {
      if (!id) {
        const farmers = await farmerApi.get()
        if (farmers.length) id = farmers[0].id
      }
      if (!id) { setLoading(false); return }
      localStorage.setItem('jalmitra_farmer', id)
      const result = await farmerApi.dashboard(id)
      setData(result)
      localStorage.setItem('jalmitra_dashboard_cache', JSON.stringify(result))
      setError('')
    } catch (e) {
      const cached = localStorage.getItem('jalmitra_dashboard_cache')
      if (cached) setData(JSON.parse(cached))
      setError('Live connection lost. Showing your last saved dashboard.')
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }
  useEffect(() => {
    document.title = 'Farmer Dashboard – JalMitra AI'
    loadDashboard()
  }, [])
  async function toggleActivity(stageName, completed) {
    const id = localStorage.getItem('jalmitra_farmer')
    await farmerApi.updateActivity(id, { stage_name: stageName, completed: !completed })
    setData(await farmerApi.dashboard(id))
  }
  if (loading) return <Shell page="dashboard" onPanel={setPanel}><div className="loading">Loading your farm...</div></Shell>
  if (!data) return <Shell page="dashboard" onPanel={setPanel}><div className="empty"><Sprout size={48}/><h1>Welcome to JalMitra AI</h1><p>Add your farm to get a live irrigation plan.</p><button className="primary" onClick={() => navigate('/setup')}>Set up my farm</button></div></Shell>

  const { farmer, predictions: pred, calendar } = data
  const weather = pred.weather
  const status = pred.irrigation.recommendation
  const statusClass = status === 'WAIT' ? 'wait' : status === 'IRRIGATE NOW' ? 'irrigate' : 'monitor'
  const chartData = (weather.daily || []).map(d => ({ name: d.date.slice(5), rain: d.rain_probability }))
  return <Shell page="dashboard" onPanel={setPanel}><div className="page-head">
    <div><p className="eyebrow">TODAY, {new Date().toLocaleDateString('en-IN', { day:'numeric', month:'short', year:'numeric' })}</p><h1>Namaste, {farmer.farmer_name}</h1></div>
    <div className="header-actions"><div className="location"><MapPin size={17}/>{farmer.village || 'My farm'}, {farmer.district || farmer.state}</div><button className="refresh-button" onClick={() => loadDashboard(true)} disabled={refreshing}><RefreshCw size={16} className={refreshing ? 'spinning' : ''}/>Refresh</button></div>
  </div>
    <div className="weather-strip">
      {!weather.available && <div className="offline"><WifiOff size={16}/> Live weather unavailable. Showing no live values.</div>}
      <WeatherCard icon="°C" label="Temperature" value={weather.temperature == null ? '--' : `${weather.temperature}°C`} />
      <WeatherCard icon="%" label="Humidity" value={weather.humidity == null ? '--' : `${weather.humidity}%`} />
      <WeatherCard icon="☂" label="Rain probability" value={pred.rainfall.probability == null ? '--' : `${pred.rainfall.probability}%`} />
      <WeatherCard icon="◒" label="Expected rain" value={weather.expected_rainfall == null ? '--' : `${weather.expected_rainfall} mm`} />
      <WeatherCard icon="↗" label="Wind" value={weather.wind_speed == null ? '--' : `${weather.wind_speed} km/h`} />
    </div>
    {panel && <div className="side-panel-backdrop" onClick={() => setPanel(null)}>
      <aside className="side-panel" onClick={(event) => event.stopPropagation()}>
        <div className="side-panel-head"><h2>{panel === 'alerts' ? 'Farm alerts' : 'Preferences'}</h2><button onClick={() => setPanel(null)} aria-label="Close"><X size={18}/></button></div>
        {panel === 'alerts' ? <div className="alert-list">
          {pred.rainfall.probability >= 90 && <div className="alert-item high"><CloudRain size={18}/><div><strong>Heavy rain likely</strong><p>Review irrigation plans before watering.</p></div></div>}
          {status === 'IRRIGATE NOW' && <div className="alert-item"><Droplets size={18}/><div><strong>Irrigation recommended</strong><p>{pred.irrigation.suggested_time}</p></div></div>}
          <div className="alert-item"><Sprout size={18}/><div><strong>{pred.current_stage} stage</strong><p>Next crop activity: {calendar.stages.find(s => s.stage_name === pred.current_stage)?.activity || 'Check the crop calendar'}</p></div></div>
        </div> : <div className="settings-list">
          <label><Languages size={17}/> Preferred language<select defaultValue={farmer.language || 'English'} onChange={(event) => farmerApi.update(localStorage.getItem('jalmitra_farmer'), { language: event.target.value })}><option>English</option><option>Hindi</option></select></label>
          <button onClick={() => navigate('/setup')}><User size={17}/>Edit farm details</button>
        </div>}
      </aside>
    </div>}
    {error && <p className="error">{error}</p>}
    <div className="dashboard-grid">
      <section className={`decision ${statusClass}`}>
        <div className="decision-head"><div className="decision-icon"><Droplets size={26}/></div><span>IRRIGATION ADVICE</span></div>
        <h2>{status === 'WAIT' ? 'RAIN ALERT! WAIT BEFORE IRRIGATION' : status === 'IRRIGATE NOW' ? 'IRRIGATION RECOMMENDED' : 'MONITOR YOUR FIELD'}</h2>
        <p>{pred.irrigation.explanation}</p>
        <div className="decision-footer"><span>{pred.irrigation.suggested_time}</span><strong>{pred.irrigation.water_requirement} mm</strong></div>
        <small>Experimental AI: {pred.irrigation.ml_model_label || 'rule-based demo'} • {pred.rainfall.source}</small>
      </section>
      <section className="workflow-card">
        <div className="card-title"><h3>How JalMitra decides</h3><span>Live process</span></div>
        <div className="workflow">
          <div className="workflow-step"><span><User size={17}/></span><strong>Farmer setup</strong><small>Farm details</small></div>
          <div className="workflow-arrow">→</div>
          <div className="workflow-step"><span><CalendarDays size={17}/></span><strong>Crop calendar</strong><small>Sowing stage</small></div>
          <div className="workflow-arrow">→</div>
          <div className="workflow-step"><span><CloudSun size={17}/></span><strong>Live weather</strong><small>Rain forecast</small></div>
          <div className="workflow-arrow">→</div>
          <div className="workflow-step"><span><BrainCircuit size={17}/></span><strong>AI prediction</strong><small>Rain probability</small></div>
          <div className="workflow-arrow">→</div>
          <div className={`workflow-step result ${statusClass}`}><span><Gauge size={17}/></span><strong>{status}</strong><small>Final decision</small></div>
        </div>
      </section>
      <section className="crop-card">
        <div className="card-title"><h3>Crop status</h3><span>{farmer.crop_name}</span></div>
        <div className="crop-ring"><Sprout size={30}/></div>
        <div className="crop-stats"><div><span>Growth stage</span><strong>{pred.current_stage}</strong></div><div><span>Days after sowing</span><strong>{pred.days_after_sowing} days</strong></div></div>
      </section>
      <section className="chart-card">
        <div className="card-title"><h3>Rain forecast</h3><span>Next 7 days</span></div>
        {chartData.length ? <ResponsiveContainer width="100%" height={170}><LineChart data={chartData}><XAxis dataKey="name"/><YAxis/><Tooltip/><Line type="monotone" dataKey="rain" stroke="#2d8a57" strokeWidth={3} dot={{ r:4 }}/></LineChart></ResponsiveContainer> : <div className="chart-empty">Forecast unavailable</div>}
      </section>
      <section className="calendar-card">
        <div className="card-title"><h3>Crop activity calendar</h3><span>{calendar.current_stage}</span></div>
        <div className="timeline">{calendar.stages.map((stage, i) => <div className={`timeline-item ${stage.stage_name === calendar.current_stage ? 'current' : ''}`} key={stage.stage_name}>
          <button className="timeline-dot" onClick={() => toggleActivity(stage.stage_name, stage.completed)} title="Mark completed">{stage.completed && <CheckCircle2 size={15}/>}</button>
          <div><strong>{stage.stage_name}</strong><small>{stage.start_date} – {stage.end_date}</small><p>{stage.activity}</p></div>
        </div>)}</div>
      </section>
      <section className="water-card">
        <div className="card-title"><h3>Water management</h3><CloudRain size={20}/></div>
        <div className="water-row"><span>Estimated need</span><strong>{pred.irrigation.water_requirement} mm</strong></div>
        <div className="water-row"><span>Soil moisture</span><strong>{pred.soil_moisture == null ? '--' : `${pred.soil_moisture}%`}</strong></div>
        <div className="water-row"><span>Water saved</span><strong>{pred.irrigation.water_saved || 0} mm</strong></div>
        <div className="water-row"><span>Last irrigation</span><strong>{farmer.last_irrigation || 'Not recorded'}</strong></div>
      </section>
    </div>
  </Shell>
}

function WeatherCard({ icon, label, value }) {
  return <div className="weather-card"><span className="weather-icon">{icon}</span><div><small>{label}</small><strong>{value}</strong></div></div>
}

export default function App() {
  return <Routes><Route path="/" element={<Dashboard/>}/><Route path="/setup" element={<Setup/>}/></Routes>
}
