from datetime import date, datetime, timedelta

CROP_CONFIG = {
    "Wheat": [
        ("Sowing", 0, 7, "Prepare fields and sow seed", "Apply light irrigation if soil is dry", "Check seed quality"),
        ("Germination", 7, 18, "Seedlings emerge", "Keep soil evenly moist", "Watch for birds and pests"),
        ("Crown Root Initiation", 18, 28, "Roots develop below the soil", "Critical light irrigation", "Remove early weeds"),
        ("Tillering", 28, 55, "Plants produce productive tillers", "Regular irrigation", "Apply recommended nitrogen"),
        ("Jointing", 55, 75, "Stem begins to grow taller", "Avoid water stress", "Scout for diseases"),
        ("Flowering", 75, 100, "Heads emerge and flower", "Critical irrigation", "Protect from lodging"),
        ("Grain Filling", 100, 125, "Grains grow and mature", "Moisture support", "Monitor grain moisture"),
        ("Harvesting", 125, 135, "Crop is ready to harvest", "Stop irrigation", "Prepare harvesting equipment"),
    ],
    "Rice": [
        ("Nursery & Sowing", 0, 20, "Raise seedlings and prepare the puddled field", "Keep nursery moist", "Prepare seedbed"),
        ("Transplanting", 20, 35, "Move healthy seedlings to the main field", "Maintain shallow standing water", "Use recommended spacing"),
        ("Tillering", 35, 70, "Plants form productive stems", "Maintain even water level", "Scout weeds and apply nutrients"),
        ("Panicle Initiation", 70, 90, "Panicles begin forming inside stems", "Avoid water stress", "Inspect for stem borer"),
        ("Flowering", 90, 115, "Flowers open and grains begin to fill", "Keep soil moisture adequate", "Protect against pests"),
        ("Grain Filling", 115, 135, "Grains mature and harden", "Reduce standing water gradually", "Monitor grain maturity"),
        ("Harvesting", 135, 150, "Crop is ready for harvest", "Stop irrigation", "Prepare harvesting tools"),
    ],
    "Maize": [
        ("Sowing", 0, 10, "Seed germinates in prepared soil", "Light irrigation if dry", "Check seed spacing"),
        ("Vegetative", 10, 45, "Leaves and stem grow rapidly", "Regular soil moisture", "Apply basal nutrients"),
        ("Tasseling", 45, 60, "Male flowers emerge", "Avoid moisture stress", "Scout stem borers"),
        ("Silking", 60, 75, "Silks emerge for pollination", "Critical irrigation", "Protect pollination"),
        ("Dough Stage", 75, 95, "Kernels begin to harden", "Maintain moisture", "Monitor pests"),
        ("Harvesting", 95, 115, "Kernels reach physiological maturity", "Stop irrigation", "Prepare harvest"),
    ],
    "Potato": [
        ("Planting", 0, 12, "Tubers sprout and establish roots", "Light regular irrigation", "Check seed tubers"),
        ("Vegetative", 12, 35, "Leaves and stems expand", "Maintain soil moisture", "Earth up soil"),
        ("Tuber Initiation", 35, 55, "New tubers begin forming", "Avoid moisture stress", "Scout late blight"),
        ("Tuber Bulking", 55, 90, "Tubers increase in size", "Regular irrigation", "Manage pests"),
        ("Maturity", 90, 110, "Foliage yellows and tubers mature", "Reduce irrigation", "Prepare for harvest"),
    ],
    "Mustard": [
        ("Sowing", 0, 10, "Seeds germinate", "Light irrigation", "Check seed depth"),
        ("Vegetative", 10, 35, "Leaves and branches develop", "Maintain available moisture", "Thin plants if needed"),
        ("Flowering", 35, 55, "Yellow flowers appear", "Critical irrigation", "Scout aphids"),
        ("Pod Filling", 55, 75, "Seeds develop inside pods", "Moisture support", "Monitor pod pests"),
        ("Maturity", 75, 110, "Pods dry and seeds mature", "Stop irrigation", "Prepare harvest"),
    ],
    "Sugarcane": [
        ("Planting", 0, 45, "Setts establish roots and shoots", "Regular irrigation", "Check sett quality"),
        ("Tillering", 45, 120, "Primary shoots multiply", "Deep, spaced irrigation", "Remove weeds"),
        ("Grand Growth", 120, 240, "Canes grow rapidly", "High water demand", "Apply fertilizer in splits"),
        ("Ripening", 240, 330, "Sugars accumulate in cane", "Reduce irrigation gradually", "Monitor cane maturity"),
        ("Harvesting", 330, 365, "Cane is ready for harvest", "Stop irrigation", "Prepare cane delivery"),
    ],
}

def generate_calendar(crop: str, sowing_date: str):
    stages = CROP_CONFIG.get(crop, CROP_CONFIG["Wheat"])
    start = date.fromisoformat(sowing_date)
    result = []
    for name, start_days, end_days, desc, irrigation, activity in stages:
        result.append({
            "stage_name": name,
            "start_date": (start + timedelta(days=start_days)).isoformat(),
            "end_date": (start + timedelta(days=end_days)).isoformat(),
            "description": desc,
            "irrigation": irrigation,
            "activity": activity,
        })
    today = date.today()
    current = result[0]["stage_name"]
    for stage in result:
        if date.fromisoformat(stage["start_date"]) <= today <= date.fromisoformat(stage["end_date"]):
            current = stage["stage_name"]
            break
    return result, current
