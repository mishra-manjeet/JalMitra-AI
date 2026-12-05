from datetime import date, timedelta

WHEAT = [
("Sowing",0,7,"Prepare seedbed and sow","Apply light irrigation","Check seed quality","Split 20 kg/acre urea only as locally advised"),
("Germination",7,18,"Seedlings emerge","Keep soil evenly moist","Watch pests","Avoid excess fertilizer"),
("Crown Root Initiation",18,28,"Roots develop below soil","Critical light irrigation","Remove weeds","Apply first N split"),
("Tillering",28,55,"Plants form productive tillers","Regular irrigation","Scout diseases","Top-dress nitrogen/Urea"),
("Jointing",55,75,"Stem grows taller","Avoid water stress","Monitor lodging","Apply balanced NPK"),
("Flowering",75,100,"Heads emerge and flower","Critical irrigation","Protect crop","Avoid heavy nitrogen"),
("Grain Filling",100,125,"Grains mature","Maintain moisture","Monitor grain moisture","Stop nitrogen"),
("Harvesting",125,135,"Crop is ready","Stop irrigation","Prepare harvesting tools","No fertilizer"),
]

CROP_DAYS = {"Wheat":135,"Rice":150,"Maize":115,"Potato":110,"Mustard":110,"Sugarcane":365}
CALENDARS = {"Wheat":WHEAT}

def build_calendar(crop_name, sowing_date):
    sowing = date.fromisoformat(sowing_date)
    crop = CROP_DAYS.get(crop_name, 135)
    stages = CALENDARS.get(crop_name)
    if not stages:
        names=["Sowing","Germination","Vegetative","Growth","Flowering","Fruiting","Maturity","Harvesting"]
        durations=[int(crop*p/100) for p in (0,8,20,38,55,72,88,100)]
        stages=[(names[i],durations[i],durations[i+1] if i<7 else durations[i],"Stage-specific field care","Check soil moisture","Monitor crop","Follow local NPK guidance") for i in range(8)]
    result=[]
    for item in stages:
        name,start,end,desc,irrigation,activity,fertilizer=item
        result.append({"stage_name":name,"start_date":(sowing+timedelta(days=start)).isoformat(),"end_date":(sowing+timedelta(days=end)).isoformat(),"description":desc,"irrigation":irrigation,"activity":activity,"fertilizer":fertilizer})
    today=date.today()
    current=result[0]["stage_name"]
    for stage in result:
        if date.fromisoformat(stage["start_date"])<=today<=date.fromisoformat(stage["end_date"]):
            current=stage["stage_name"]
            break
    days=max(0,(today-sowing).days)
    return {"crop":crop_name,"current_stage":current,"days_after_sowing":days,"stages":result}
