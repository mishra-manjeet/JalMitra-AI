from fastapi import APIRouter, HTTPException
from datetime import date
from ..schemas import FarmerCreate
from ..database import connect
from ..services.weather import get_weather
from ..services.crop_calendar import generate_calendar
from ..services.decision_engine import recommend
from ..ml.predict import predict_rainfall, predict_irrigation

router = APIRouter()

@router.post("/farmer")
def save_farmer(payload: FarmerCreate):
    con = connect()
    cur = con.cursor()
    cur.execute("""INSERT INTO farmers
    (farmer_name,village,district,state,language,latitude,longitude,land_area,land_unit,soil_type,crop_name,sowing_date,harvest_date,irrigation_method,last_irrigation)
    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
    (payload.farmer_name,payload.village,payload.district,payload.state,payload.language,payload.latitude,payload.longitude,
     payload.land_area,payload.land_unit,payload.soil_type,payload.crop_name,payload.sowing_date,payload.harvest_date,
     payload.irrigation_method,payload.last_irrigation))
    farmer_id = cur.lastrowid
    calendar, _ = generate_calendar(payload.crop_name, payload.sowing_date)
    cur.executemany("INSERT INTO activities (farmer_id,stage_name,activity,activity_date,completed) VALUES (?,?,?,?,0)",
                    [(farmer_id, s["stage_name"], s["activity"], s["start_date"]) for s in calendar])
    con.commit()
    con.close()
    return {"id": farmer_id, "message": "Farm saved"}

@router.get("/farmer")
def list_farmers():
    con = connect()
    rows = con.execute("SELECT * FROM farmers ORDER BY id DESC").fetchall()
    con.close()
    return [dict(r) for r in rows]

def get_farmer(farmer_id: int):
    con = connect()
    row = con.execute("SELECT * FROM farmers WHERE id=?", (farmer_id,)).fetchone()
    con.close()
    if not row:
        raise HTTPException(404, "Farmer not found")
    return dict(row)

@router.get("/weather/{farmer_id}")
async def weather(farmer_id: int):
    farmer = get_farmer(farmer_id)
    return await get_weather(farmer["latitude"], farmer["longitude"])

@router.get("/calendar/{farmer_id}")
def calendar(farmer_id: int):
    farmer = get_farmer(farmer_id)
    stages, current = generate_calendar(farmer["crop_name"], farmer["sowing_date"])
    con = connect()
    completed = {r["activity"]: bool(r["completed"]) for r in con.execute(
        "SELECT activity,completed FROM activities WHERE farmer_id=?", (farmer_id,))}
    con.close()
    for stage in stages:
        stage["completed"] = completed.get(stage["activity"], False)
    return {"crop": farmer["crop_name"], "current_stage": current, "stages": stages}

@router.patch("/farmer/{farmer_id}")
def update_farmer(farmer_id: int, payload: dict):
    farmer = get_farmer(farmer_id)
    allowed = {
        "farmer_name","village","district","state","language","latitude","longitude","land_area",
        "land_unit","soil_type","crop_name","sowing_date","harvest_date","irrigation_method","last_irrigation"
    }
    updates = {key: value for key, value in payload.items() if key in allowed}
    if not updates:
        return {"success": True}
    con = connect()
    assignments = ", ".join(f"{key}=?" for key in updates)
    con.execute(f"UPDATE farmers SET {assignments} WHERE id=?", (*updates.values(), farmer_id))
    con.commit()
    con.close()
    return {"success": True, "message": "Farm details updated"}

@router.patch("/activities/{farmer_id}")
def update_activity(farmer_id: int, body: dict):
    con = connect()
    con.execute("UPDATE activities SET completed=? WHERE farmer_id=? AND stage_name=?",
                (1 if body.get("completed") else 0, farmer_id, body.get("stage_name")))
    con.commit()
    con.close()
    return {"success": True}

@router.get("/predictions/{farmer_id}")
async def predictions(farmer_id: int):
    farmer = get_farmer(farmer_id)
    weather = await get_weather(farmer["latitude"], farmer["longitude"])
    sowing = date.fromisoformat(farmer["sowing_date"])
    days = max(0, (date.today() - sowing).days)
    _, stage = generate_calendar(farmer["crop_name"], farmer["sowing_date"])
    rain_probability = weather["rain_probability"]
    rainfall_amount = weather["expected_rainfall"]
    if rain_probability is None:
        rain_probability = None
        moisture = None
    else:
        moisture = 42 - (rain_probability * 0.12) + ((days % 11) * 0.7)
        moisture = round(max(12, min(48, moisture)), 1)
    ml_rain_probability = predict_rainfall(weather) if weather["available"] else None
    if ml_rain_probability is not None:
        # Live weather remains the primary forecast; the trained model supplies an experimental model view.
        rain_probability = ml_rain_probability
    result = recommend(farmer["crop_name"], stage, days, farmer["soil_type"], moisture,
                       weather["temperature"], weather["humidity"], rain_probability, rainfall_amount)
    ml_label = predict_irrigation(farmer["crop_name"], stage, farmer["soil_type"], moisture,
                                  rain_probability, rainfall_amount, weather["temperature"])
    if ml_label:
        result["ml_model_label"] = ml_label
    return {
        "rainfall": {
            "probability": rain_probability,
            "amount": rainfall_amount,
            "confidence": "Experimental demo model" if weather["available"] else "Unavailable",
            "source": weather["source"],
        },
        "irrigation": result,
        "soil_moisture": moisture,
        "days_after_sowing": days,
        "current_stage": stage,
        "weather": weather,
    }

@router.get("/dashboard/{farmer_id}")
async def dashboard(farmer_id: int):
    farmer = get_farmer(farmer_id)
    pred = await predictions(farmer_id)
    calendar = calendar_data(farmer_id)
    return {"farmer": farmer, "predictions": pred, "calendar": calendar}

def calendar_data(farmer_id: int):
    farmer = get_farmer(farmer_id)
    stages, current = generate_calendar(farmer["crop_name"], farmer["sowing_date"])
    con = connect()
    completed = {r["activity"]: bool(r["completed"]) for r in con.execute(
        "SELECT activity,completed FROM activities WHERE farmer_id=?", (farmer_id,))}
    con.close()
    for stage in stages:
        stage["completed"] = completed.get(stage["activity"], False)
    return {"crop": farmer["crop_name"], "current_stage": current, "stages": stages}
