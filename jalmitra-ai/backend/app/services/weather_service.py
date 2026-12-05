import logging
import httpx
from datetime import datetime

logger = logging.getLogger(__name__)

async def fetch_weather(lat, lon, scenario=None):
    if scenario:
        rain_map={"heavy":(96,18),"rain":(72,6),"dry":(8,0)}
        prob,rain=rain_map.get(scenario,(72,6))
        return {"source":"Demo Weather Simulator","available":True,"demo":True,"temperature":29.0,"humidity":78,"precipitation":rain,"rain_probability":prob,"expected_rainfall":rain,"wind_speed":11.0,"cloud_cover":85,"daily":[{"date":f"Day {i+1}","rain_probability":prob if i<2 else prob-i*10,"rainfall":rain if i<2 else 0} for i in range(7)],"updated_at":datetime.now().isoformat()}
    url="https://api.open-meteo.com/v1/forecast"
    params={"latitude":lat,"longitude":lon,"current":"temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,cloud_cover,weather_code","hourly":"precipitation_probability,precipitation","daily":"temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum","timezone":"Asia/Kolkata","forecast_days":7}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(20.0, connect=10.0)) as client:
            r=await client.get(url,params=params)
            r.raise_for_status()
            data=r.json()
        current=data["current"]; hourly=data["hourly"]; daily=data["daily"]
        return {"source":"Open-Meteo live","available":True,"demo":False,"temperature":current["temperature_2m"],"humidity":current["relative_humidity_2m"],"precipitation":current["precipitation"],"rain_probability":round(max(hourly["precipitation_probability"][:24])), "expected_rainfall":round(sum(hourly["precipitation"][:24]),1),"wind_speed":current["wind_speed_10m"],"cloud_cover":current["cloud_cover"],"weather_code":current["weather_code"],"daily":[{"date":daily["time"][i],"high":daily["temperature_2m_max"][i],"low":daily["temperature_2m_min"][i],"rain_probability":daily["precipitation_probability_max"][i],"rainfall":daily["precipitation_sum"][i]} for i in range(len(daily["time"]))],"updated_at":datetime.now().isoformat()}
    except (httpx.HTTPError, KeyError, TypeError, ValueError, IndexError) as exc:
        logger.warning("Open-Meteo weather lookup failed: %s", exc)
        return {"source":"Unavailable","available":False,"demo":False,"temperature":None,"humidity":None,"precipitation":None,"rain_probability":None,"expected_rainfall":None,"wind_speed":None,"cloud_cover":None,"daily":[],"updated_at":None,"message":"Live weather unavailable"}
