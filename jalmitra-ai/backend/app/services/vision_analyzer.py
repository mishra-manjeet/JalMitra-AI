from PIL import Image, ImageStat
import numpy as np

def analyze(path, scan_type):
    image=Image.open(path).convert("RGB")
    small=image.resize((128,128))
    rgb=np.asarray(small)/255.0
    hsv=rgb_to_hsv(rgb)
    mean=rgb.mean(axis=(0,1))
    std=rgb.std(axis=(0,1))
    r,g,b=mean
    if scan_type=="soil":
        darkness=float(1-b)
        moisture=int(max(8,min(80,100*(b*.55+r*.25+g*.20))))
        soil_type="Moist/Loamy" if moisture>38 else "Dry/Cracked"
        return {"scan_type":"soil","soil_state":soil_type,"estimated_moisture_percent":moisture,"confidence":round(max(55,min(92,(1-rgb.std())*100)),1),"rgb_mean":[round(r*255,1),round(g*255,1),round(b*255,1)],"insight":"Image-based soil estimate; confirm with field touch test."}
    yellowness=float(max(0,g-r))
    stress=int(max(5,min(95,(yellowness*120+(1-g)*35))))
    status="Healthy/Green" if stress<35 else ("Moderate Yellowing" if stress<65 else "High Leaf Stress")
    return {"scan_type":"crop","leaf_status":status,"stress_percent":stress,"confidence":round(max(55,min(92,100-rgb.std()*100)),1),"rgb_mean":[round(r*255,1),round(g*255,1),round(b*255,1)],"insight":"Leaf color and texture scan; follow-up field inspection is recommended."}

def rgb_to_hsv(rgb):
    from colorsys import rgb_to_hsv as cvt
    out=np.empty(rgb.shape)
    for i in range(rgb.shape[0]):
        for j in range(rgb.shape[1]):
            out[i,j]=cvt(*rgb[i,j])
    return out
