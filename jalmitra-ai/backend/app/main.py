from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from datetime import date,timedelta
import os
from .database.db import Base,engine,SessionLocal
from .models import farm_models
from .routes import farmers,intelligence,media

app=FastAPI(title="JalMitra AI",version="2.0")
cors_origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
cors_origins.extend(
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
)
app.add_middleware(CORSMiddleware,allow_origins=cors_origins,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
UPLOAD=Path(__file__).resolve().parent.parent/"uploads"; UPLOAD.mkdir(parents=True,exist_ok=True)
app.mount("/uploads",StaticFiles(directory=UPLOAD),name="uploads")
app.include_router(farmers.router)
app.include_router(intelligence.router)
app.include_router(media.router)

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    db=SessionLocal()
    if db.query(farm_models.Farmer).count()==0:
        farmer=farm_models.Farmer(name="Ramesh Kumar",village="Bihta",district="Patna",state="Bihar",language="hi",latitude=25.5941,longitude=85.1376)
        db.add(farmer); db.flush()
        wheat=farm_models.Field(farmer_id=farmer.id,name="Wheat Khet",land_area=2.5,land_unit="acre",soil_type="Loamy",crop_name="Wheat",sowing_date=(date.today()-timedelta(days=20)).isoformat(),harvest_date=(date.today()+timedelta(days=115)).isoformat(),irrigation_method="Flood",last_irrigation=(date.today()-timedelta(days=7)).isoformat(),latitude=25.5941,longitude=85.1376,soil_moisture=32)
        rice=farm_models.Field(farmer_id=farmer.id,name="Rice Khet",land_area=1.5,land_unit="acre",soil_type="Silty",crop_name="Rice",sowing_date=(date.today()-timedelta(days=35)).isoformat(),harvest_date=(date.today()+timedelta(days=115)).isoformat(),irrigation_method="Flood",last_irrigation=(date.today()-timedelta(days=3)).isoformat(),latitude=25.563,longitude=84.87,soil_moisture=46)
        db.add(wheat); db.add(rice); db.commit()
    db.close()

@app.get("/api/health")
def health(): return {"status":"ok","service":"JalMitra AI"}
