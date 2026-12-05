import asyncio
import logging
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import httpx

logger = logging.getLogger(__name__)
_CACHE_TTL_SECONDS = 600
_weather_cache = {}


def _unavailable_weather():
    return {
        "source": "Unavailable",
        "available": False,
        "demo": False,
        "temperature": None,
        "humidity": None,
        "precipitation": None,
        "rain_probability": None,
        "expected_rainfall": None,
        "wind_speed": None,
        "cloud_cover": None,
        "daily": [],
        "updated_at": None,
        "message": "Live weather unavailable",
    }


def _simulated_weather(scenario):
    rain_map = {"heavy": (96, 18), "rain": (72, 6), "dry": (8, 0)}
    probability, rainfall = rain_map.get(scenario, (72, 6))
    return {
        "source": "Demo Weather Simulator",
        "available": True,
        "demo": True,
        "temperature": 29.0,
        "humidity": 78,
        "precipitation": rainfall,
        "rain_probability": probability,
        "expected_rainfall": rainfall,
        "wind_speed": 11.0,
        "cloud_cover": 85,
        "daily": [
            {
                "date": f"Day {day + 1}",
                "rain_probability": probability if day < 2 else probability - day * 10,
                "rainfall": rainfall if day < 2 else 0,
            }
            for day in range(7)
        ],
        "updated_at": datetime.now().isoformat(),
    }


def _parse_weather(data):
    current = data["current"]
    hourly = data["hourly"]
    daily = data["daily"]
    probabilities = [
        value
        for value in hourly["precipitation_probability"][:24]
        if isinstance(value, (int, float))
    ]
    rainfall = [
        value
        for value in hourly["precipitation"][:24]
        if isinstance(value, (int, float))
    ]
    return {
        "source": "Open-Meteo live",
        "available": True,
        "demo": False,
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "precipitation": current["precipitation"],
        "rain_probability": round(max(probabilities)) if probabilities else 0,
        "expected_rainfall": round(sum(rainfall), 1),
        "wind_speed": current["wind_speed_10m"],
        "cloud_cover": current["cloud_cover"],
        "weather_code": current["weather_code"],
        "daily": [
            {
                "date": daily["time"][index],
                "high": daily["temperature_2m_max"][index],
                "low": daily["temperature_2m_min"][index],
                "rain_probability": daily["precipitation_probability_max"][index],
                "rainfall": daily["precipitation_sum"][index],
            }
            for index in range(len(daily["time"]))
        ],
        "updated_at": datetime.now().isoformat(),
    }


async def _fetch_met_no_weather(latitude, longitude):
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(15.0, connect=10.0)
    ) as client:
        response = await client.get(
            "https://api.met.no/weatherapi/locationforecast/2.0/compact",
            params={"lat": latitude, "lon": longitude},
            headers={
                "User-Agent": (
                    "JalMitraAI/2.0 "
                    "https://github.com/mishra-manjeet/JalMitra-AI"
                )
            },
        )
        response.raise_for_status()
        payload = response.json()

    timeseries = payload["properties"]["timeseries"]
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    end = now + timedelta(hours=24)
    days = {}
    next_day_rainfall = 0.0
    for point in timeseries:
        point_time = datetime.fromisoformat(
            point["time"].replace("Z", "+00:00")
        ).astimezone(ZoneInfo("Asia/Kolkata"))
        data = point["data"]
        details = data["instant"]["details"]
        day = point_time.date().isoformat()
        rainfall = (
            data.get("next_1_hours", {})
            .get("details", {})
            .get("precipitation_amount")
        )
        if day not in days:
            days[day] = {
                "high": details["air_temperature"],
                "low": details["air_temperature"],
                "rainfall": 0.0,
            }
        days[day]["high"] = max(days[day]["high"], details["air_temperature"])
        days[day]["low"] = min(days[day]["low"], details["air_temperature"])
        if isinstance(rainfall, (int, float)):
            days[day]["rainfall"] += rainfall
            if now <= point_time < end:
                next_day_rainfall += rainfall

    current = timeseries[0]["data"]["instant"]["details"]
    daily = [
        {
            "date": day,
            "high": values["high"],
            "low": values["low"],
            "rain_probability": None,
            "rainfall": round(values["rainfall"], 1),
        }
        for day, values in list(days.items())[:7]
    ]
    return {
        "source": "MET Norway fallback",
        "available": True,
        "demo": False,
        "temperature": current["air_temperature"],
        "humidity": current["relative_humidity"],
        "precipitation": None,
        "rain_probability": None,
        "expected_rainfall": round(next_day_rainfall, 1),
        "wind_speed": current["wind_speed"],
        "cloud_cover": current["cloud_area_fraction"],
        "daily": daily,
        "updated_at": datetime.now().isoformat(),
    }


async def fetch_weather_many(locations, scenario=None):
    if scenario:
        return [_simulated_weather(scenario) for _ in locations]

    now = time.monotonic()
    results = [None] * len(locations)
    pending = []
    pending_indexes = []
    for index, (latitude, longitude) in enumerate(locations):
        key = (float(latitude), float(longitude))
        cached = _weather_cache.get(key)
        if cached and now - cached[0] < _CACHE_TTL_SECONDS:
            results[index] = cached[1].copy()
        else:
            pending.append(key)
            pending_indexes.append(index)

    if not pending:
        return results

    params = {
        "latitude": ",".join(str(latitude) for latitude, _ in pending),
        "longitude": ",".join(str(longitude) for _, longitude in pending),
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,cloud_cover,weather_code",
        "hourly": "precipitation_probability,precipitation",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum",
        "timezone": "Asia/Kolkata",
        "forecast_days": 7,
    }
    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(20.0, connect=10.0)
        ) as client:
            response = await client.get(
                "https://api.open-meteo.com/v1/forecast", params=params
            )
            response.raise_for_status()
            payload = response.json()
        locations_data = payload if isinstance(payload, list) else [payload]
        if len(locations_data) != len(pending):
            raise ValueError("Open-Meteo returned an unexpected number of locations")
        for key, index, location_data in zip(pending, pending_indexes, locations_data):
            weather = _parse_weather(location_data)
            _weather_cache[key] = (time.monotonic(), weather)
            results[index] = weather.copy()
    except (httpx.HTTPError, KeyError, TypeError, ValueError, IndexError) as exc:
        logger.warning("Open-Meteo weather lookup failed: %s", exc)
        try:
            fallback = await asyncio.gather(
                *(_fetch_met_no_weather(*key) for key in pending)
            )
            for key, index, weather in zip(pending, pending_indexes, fallback):
                _weather_cache[key] = (time.monotonic(), weather)
                results[index] = weather.copy()
        except (httpx.HTTPError, KeyError, TypeError, ValueError, IndexError) as fallback_exc:
            logger.warning("MET Norway fallback failed: %s", fallback_exc)
            for index in pending_indexes:
                results[index] = _unavailable_weather()
    return results


async def fetch_weather(lat, lon, scenario=None):
    return (await fetch_weather_many([(lat, lon)], scenario))[0]
