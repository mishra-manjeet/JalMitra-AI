import httpx
from datetime import datetime

async def get_weather(lat: float, lon: float):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,cloud_cover,weather_code",
        "hourly": "precipitation_probability,precipitation",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum",
        "timezone": "auto",
        "forecast_days": 7,
    }
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            r = await client.get(url, params=params)
            r.raise_for_status()
            data = r.json()
        current = data["current"]
        hourly = data["hourly"]
        daily = data["daily"]
        # Find probabilities for the next 24 hours, independent of current rain.
        next24_prob = max(hourly["precipitation_probability"][:24])
        next24_rain = sum(hourly["precipitation"][:24])
        return {
            "source": "Open-Meteo live",
            "available": True,
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "precipitation": current["precipitation"],
            "rain_probability": round(next24_prob or 0),
            "expected_rainfall": round(next24_rain or 0, 1),
            "wind_speed": current["wind_speed_10m"],
            "cloud_cover": current["cloud_cover"],
            "weather_code": current["weather_code"],
            "daily": [
                {
                    "date": daily["time"][i],
                    "high": daily["temperature_2m_max"][i],
                    "low": daily["temperature_2m_min"][i],
                    "rain_probability": daily["precipitation_probability_max"][i],
                    "rainfall": daily["precipitation_sum"][i],
                }
                for i in range(len(daily["time"]))
            ],
            "updated_at": datetime.now().isoformat(),
        }
    except Exception:
        return {
            "source": "Unavailable",
            "available": False,
            "temperature": None,
            "humidity": None,
            "precipitation": None,
            "rain_probability": None,
            "expected_rainfall": None,
            "wind_speed": None,
            "cloud_cover": None,
            "daily": [],
            "updated_at": None,
        }
