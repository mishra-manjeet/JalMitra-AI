from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..database.db import get_db
from ..models.farm_models import Farmer,Field,CropActivityLog
from ..services.weather_service import fetch_weather_many
from ..services.calendar_engine import build_calendar
from ..services.decision_engine import hybrid_decision,ml_rainfall

router=APIRouter(prefix="/api",tags=["intelligence"])

class SimulateIn(BaseModel):
    scenario:str="dry"

@router.get("/dashboard/{farmer_id}")
async def dashboard(farmer_id:int,scenario:str|None=None,db:Session=Depends(get_db)):
    farmer=db.query(Farmer).filter(Farmer.id==farmer_id).first()
    if not farmer: raise HTTPException(404,"Farmer not found")
    farmer_fields=db.query(Field).filter(Field.farmer_id==farmer_id).all()
    weather_data=await fetch_weather_many(
        [
            (field.latitude or farmer.latitude, field.longitude or farmer.longitude)
            for field in farmer_fields
        ],
        scenario,
    )
    fields=[]
    for field,weather in zip(farmer_fields,weather_data):
        calendar=build_calendar(field.crop_name,field.sowing_date)
        stage_idx=next((i for i,s in enumerate(calendar["stages"]) if s["stage_name"]==calendar["current_stage"]),0)
        rain_prob=weather["rain_probability"]
        if weather["available"]:
            model_prob=ml_rainfall(weather)
            if model_prob is not None:
                rain_prob=round(model_prob if rain_prob is None else (rain_prob*0.55+model_prob*0.45),1)
        moisture=field.soil_moisture or 32
        try:
            days_since=(__import__("datetime").date.today()-__import__("datetime").date.fromisoformat(field.last_irrigation)).days if field.last_irrigation else 7
        except Exception: days_since=7
        decision=hybrid_decision({"crop_name":field.crop_name,"soil_type":field.soil_type,"land_area":field.land_area},stage_idx,calendar["days_after_sowing"],rain_prob,weather["expected_rainfall"],moisture,weather["temperature"],weather["humidity"],days_since)
        activities=[]
        logs={x.activity_date:x.completed for x in db.query(CropActivityLog).filter(CropActivityLog.field_id==field.id).all()}
        for stage in calendar["stages"]:
            activities.append({**stage,"completed":logs.get(stage["start_date"],False)})
        fields.append({"id":field.id,"name":field.name,"crop_name":field.crop_name,"sowing_date":field.sowing_date,"harvest_date":field.harvest_date,"soil_type":field.soil_type,"soil_moisture":moisture,"irrigation_method":field.irrigation_method,"last_irrigation":field.last_irrigation,"latitude":field.latitude,"longitude":field.longitude,"weather":weather,"calendar":calendar,"activities":activities,"irrigation":decision})
    return {"farmer":{"id":farmer.id,"name":farmer.name,"village":farmer.village,"district":farmer.district,"state":farmer.state,"language":farmer.language},"fields":fields}

class ActivityIn(BaseModel):
    activity_date:str
    completed:bool

@router.patch("/fields/{field_id}/activities")
def update_activity(field_id:int,payload:ActivityIn,db:Session=Depends(get_db)):
    field=db.query(Field).filter(Field.id==field_id).first()
    if not field: raise HTTPException(404,"Field not found")
    log=db.query(CropActivityLog).filter(CropActivityLog.field_id==field_id,CropActivityLog.activity_date==payload.activity_date).first()
    if not log:
        log=CropActivityLog(field_id=field_id,activity_date=payload.activity_date,stage_name="",activity="")
    log.completed=payload.completed
    db.add(log); db.commit()
    return {"success":True}

@router.post("/dashboard/{farmer_id}/simulate")
async def simulate(farmer_id:int,payload:SimulateIn,db:Session=Depends(get_db)):
    return await dashboard(farmer_id,payload.scenario,db)
