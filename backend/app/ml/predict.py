from pathlib import Path
import joblib
import pandas as pd

MODELS = Path(__file__).resolve().parent.parent.parent / "ml" / "models"

def predict_rainfall(weather):
    path = MODELS / "rainfall_model.joblib"
    if not path.exists():
        return None
    model = joblib.load(path)
    row = pd.DataFrame([{
        "temperature": weather["temperature"] or 28,
        "humidity": weather["humidity"] or 65,
        "pressure": 1008,
        "wind_speed": weather["wind_speed"] or 10,
        "cloud_cover": weather["cloud_cover"] or 50,
        "previous_rainfall": weather["precipitation"] or 0,
    }])
    probability = model.predict_proba(row)[0]
    index = list(model.classes_).index(1) if 1 in model.classes_ else 1
    return round(float(probability[index]) * 100, 1)

def predict_irrigation(crop, stage, soil, moisture, rain_probability, rainfall_amount, temperature):
    path = MODELS / "irrigation_model.joblib"
    if not path.exists():
        return None
    model = joblib.load(path)
    row = pd.DataFrame([{
        "crop": crop,
        "stage": stage,
        "soil": soil,
        "moisture": moisture or 30,
        "rain_probability": rain_probability or 0,
        "rainfall_amount": rainfall_amount or 0,
        "temperature": temperature or 28,
    }])
    return str(model.predict(row)[0])
