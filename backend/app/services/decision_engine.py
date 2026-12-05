def recommend(crop, stage, days_after_sowing, soil, moisture, temperature, humidity,
              rain_probability, rainfall_amount, ml_label=None):
    moisture_threshold = 35 if stage in ("Germination", "Flowering") else 28
    if rain_probability is not None and rain_probability >= 90 and rainfall_amount is not None:
        if rainfall_amount >= 8:
            return {
                "recommendation": "WAIT",
                "suggested_time": "Wait and check again in 6-12 hours",
                "water_requirement": 0,
                "water_saved": round(max(rainfall_amount - 2, 0) * 2.5, 1),
                "explanation": "Heavy rain is likely and may meet the immediate crop water requirement.",
            }
    if moisture is not None and moisture < moisture_threshold:
        return {
            "recommendation": "IRRIGATE NOW",
            "suggested_time": "Within the next 2-4 hours",
            "water_requirement": round(18 + max(0, moisture_threshold - moisture) * 0.55, 1),
            "water_saved": 0,
            "explanation": "Rainfall is low and soil moisture is below the configured level for this growth stage.",
        }
    if rain_probability is not None and rain_probability >= 60:
        return {
            "recommendation": "MONITOR",
            "suggested_time": "Recheck before evening",
            "water_requirement": 8,
            "water_saved": 2,
            "explanation": "Rain is possible, but moisture and expected rainfall are uncertain.",
        }
    return {
        "recommendation": "MONITOR",
        "suggested_time": "Recheck soil moisture tomorrow",
        "water_requirement": round(max(6, (moisture_threshold - (moisture or 30)) * 0.5), 1),
        "water_saved": 0,
        "explanation": "Conditions are uncertain; check soil moisture and the forecast again.",
    }
