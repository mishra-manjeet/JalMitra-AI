from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from pathlib import Path
import uuid
from ..database.db import get_db
from ..models.farm_models import Field,MediaScan
from ..services.vision_analyzer import analyze

router=APIRouter(prefix="/api/media",tags=["media"])
UPLOAD=Path(__file__).resolve().parent.parent.parent/"uploads"; UPLOAD.mkdir(parents=True,exist_ok=True)

@router.post("/analyze")
async def analyze_media(field_id:int=Form(None),scan_type:str=Form("soil"),file:UploadFile=File(...),db:Session=Depends(get_db)):
    if scan_type not in ("soil","crop"): raise HTTPException(400,"scan_type must be soil or crop")
    if field_id:
        if not db.query(Field).filter(Field.id==field_id).first(): raise HTTPException(404,"Field not found")
    suffix=Path(file.filename).suffix or ".jpg"
    name=f"{uuid.uuid4().hex}{suffix}"
    path=UPLOAD/name
    path.write_bytes(await file.read())
    try: result=analyze(path,scan_type)
    except Exception as exc: raise HTTPException(400,f"Could not analyze image: {exc}")
    score=result.get("estimated_moisture_percent",result.get("stress_percent",0))
    scan=MediaScan(field_id=field_id,scan_type=scan_type,file_name=name,result=result["insight"],score=float(score))
    db.add(scan); db.commit(); db.refresh(scan)
    if field_id and scan_type=="soil":
        field=db.query(Field).filter(Field.id==field_id).first()
        field.soil_moisture=float(score); db.commit()
    return {"id":scan.id,"file_url":f"/uploads/{name}",**result}
