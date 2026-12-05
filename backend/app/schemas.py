from pydantic import BaseModel
from typing import Optional

class FarmerCreate(BaseModel):
    farmer_name: str
    village: str = ""
    district: str = ""
    state: str = "Bihar"
    language: str = "English"
    latitude: float = 25.5941
    longitude: float = 85.1376
    land_area: float = 1.0
    land_unit: str = "Acre"
    soil_type: str = "Loamy"
    crop_name: str = "Wheat"
    sowing_date: str
    harvest_date: str = ""
    irrigation_method: str = "Flood Irrigation"
    last_irrigation: str = ""
