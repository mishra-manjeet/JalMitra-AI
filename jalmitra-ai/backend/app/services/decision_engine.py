from pathlib import Path
import joblib
import pandas as pd

MODELS=Path(__file__).resolve().parent.parent.parent/"ml"/"models"

def ml_rainfall(weather):
    path=MODELS/"rainfall_model.joblib"
    if not path.exists(): return None
    model=joblib.load(path)
    row=pd.DataFrame([{"temperature":weather["temperature"] or 29,"humidity":weather["humidity"] or 70,"pressure":1008,"wind_speed":weather["wind_speed"] or 10,"cloud_cover":weather["cloud_cover"] or 60,"prev_rainfall":weather["precipitation"] or 0,"weather_code":weather.get("weather_code",3)}])
    proba=model.predict_proba(row)[0]
    if 1 in model.classes_: probability=float(proba[list(model.classes_).index(1)]*100)
    else: probability=0
    return round(probability,1)

def ml_irrigation(payload):
    path=MODELS/"irrigation_model.joblib"
    if not path.exists(): return None
    model=joblib.load(path)
    row=pd.DataFrame([payload])
    return str(model.predict(row)[0])

def hybrid_decision(field,stage,days,rain_prob,rain_mm,moisture,temp,humidity,days_since):
    demand={"Wheat":10,"Rice":18,"Maize":12,"Potato":14,"Mustard":8,"Sugarcane":20}.get(field["crop_name"],10)
    label="MONITOR"
    explanation="Weather and soil conditions are uncertain; recheck before irrigation."
    if rain_prob is not None and rain_prob>90 and rain_mm is not None and rain_mm>=demand:
        label="WAIT"
        explanation="Rainfall is very likely and sufficient to meet this crop stage's immediate water demand."
    elif moisture is not None and moisture<25 and rain_prob is not None and rain_prob<70:
        label="IRRIGATE_NOW"
        explanation="Soil moisture is low and the chance of useful rainfall is limited."
    ml_label=ml_irrigation({"crop_type":field["crop_name"],"growth_stage_idx":stage,"days_after_sowing":days,"soil_type":field["soil_type"],"soil_moisture":moisture or 30,"temperature":temp or 29,"humidity":humidity or 70,"rain_probability":rain_prob or 0,"expected_rain_mm":rain_mm or 0,"days_since_last_irrigation":days_since})
    liters=0.0
    if label=="WAIT":
        liters=max(0,rain_mm/demand)*field["land_area"]*500
        liters=round(liters,0)
    cost=round(liters/1000*3.5,2)
    return {"recommendation":label,"explanation":explanation,"water_saved_liters":liters,"money_saved_inr":cost,"ml_model_label":ml_label,"experimental_tag":"Experimental ML Model (Bihar Agro-Climatic Synthetic Data)"}
