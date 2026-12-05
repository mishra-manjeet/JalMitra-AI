from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..database.db import get_db
from ..models.farm_models import Farmer, Field

router=APIRouter(prefix="/api",tags=["farmers"])

class FarmerIn(BaseModel):
    name:str
    village:str=""
    district:str="Patna"
    state:str="Bihar"
    language:str="en"
    latitude:float=25.5941
    longitude:float=85.1376

class FieldIn(BaseModel):
    name:str="Main Field"
    land_area:float=1.0
    land_unit:str="acre"
    soil_type:str="Loamy"
    crop_name:str="Wheat"
    sowing_date:str
    harvest_date:str=""
    irrigation_method:str="Flood"
    last_irrigation:str=""
    latitude:float=25.5941
    longitude:float=85.1376

@router.post("/farmers")
def create_farmer(payload:FarmerIn,db:Session=Depends(get_db)):
    farmer=Farmer(**payload.model_dump())
    db.add(farmer); db.commit(); db.refresh(farmer)
    return {"id":farmer.id,"name":farmer.name}

@router.get("/farmers")
def list_farmers(db:Session=Depends(get_db)):
    return [{"id":f.id,"name":f.name,"village":f.village,"district":f.district,"state":f.state,"language":f.language,"latitude":f.latitude,"longitude":f.longitude} for f in db.query(Farmer).all()]

@router.post("/farmers/{farmer_id}/fields")
def add_field(farmer_id:int,payload:FieldIn,db:Session=Depends(get_db)):
    if not db.query(Farmer).filter(Farmer.id==farmer_id).first(): raise HTTPException(404,"Farmer not found")
    field=Field(farmer_id=farmer_id,soil_moisture=32.0,**payload.model_dump())
    db.add(field); db.commit(); db.refresh(field)
    return {"id":field.id,"crop_name":field.crop_name}
