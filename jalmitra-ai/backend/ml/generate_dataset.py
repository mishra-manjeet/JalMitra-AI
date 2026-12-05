from pathlib import Path
import numpy as np
import pandas as pd

def generate(n=5000, seed=42):
    rng=np.random.default_rng(seed)
    zones=np.random.default_rng(seed).choice(["North Bihar Flood Plain","South Bihar Drought Zone","Patna Alluvial","Gaya Drought","Nalanda","Muzaffarpur","Bhagalpur"],n)
    temperature=rng.normal(29,6,n).clip(12,43)
    humidity=rng.normal(69,17,n).clip(25,100)
    pressure=rng.normal(1008,7,n).clip(985,1025)
    wind=rng.normal(11,6,n).clip(0,40)
    cloud=rng.normal(52,27,n).clip(0,100)
    prev=rng.gamma(2.2,3,n).clip(0,45)
    code=rng.choice([0,1,2,3,61,63,80,95],n,p=[.18,.12,.12,.10,.18,.14,.10,.06])
    score=(humidity-52)*.018+(cloud-38)*.014+(1012-pressure)*.018+prev*.025-(temperature-28)*.012+(code>=61)*.16
    rain_prob=(1/(1+np.exp(-score))*100).clip(2,98)
    rain_binary=(rain_prob+rng.normal(0,12,n)>55).astype(int)
    crops=rng.choice(["Wheat","Rice","Maize","Potato","Mustard","Sugarcane"],n)
    stages=rng.integers(0,8,n)
    days=rng.integers(0,170,n)
    soils=rng.choice(["Sandy","Clay","Loamy","Silty","Other"],n)
    moisture=rng.normal(34,13,n).clip(5,60)
    expected=rng.gamma(2.2,3,n).clip(0,35)
    since=rng.integers(0,20,n)
    labels=[]
    for i in range(n):
        if rain_prob[i]>90 and expected[i]>=8:
            labels.append("WAIT")
        elif moisture[i]<25 and rain_prob[i]<70:
            labels.append("IRRIGATE_NOW")
        else:
            labels.append("MONITOR")
    rain=pd.DataFrame({"temperature":temperature,"humidity":humidity,"pressure":pressure,"wind_speed":wind,"cloud_cover":cloud,"prev_rainfall":prev,"weather_code":code,"zone":zones,"rain_probability":rain_prob,"rainfall":rain_binary})
    irrigation=pd.DataFrame({"crop_type":crops,"growth_stage_idx":stages,"days_after_sowing":days,"soil_type":soils,"soil_moisture":moisture,"temperature":temperature,"humidity":humidity,"rain_probability":rain_prob,"expected_rain_mm":expected,"days_since_last_irrigation":since,"recommendation":labels})
    base=Path(__file__).resolve().parent
    base.mkdir(parents=True,exist_ok=True)
    rain.to_csv(base/"rainfall_synthetic.csv",index=False)
    irrigation.to_csv(base/"irrigation_synthetic.csv",index=False)
    return rain,irrigation

if __name__=="__main__":
    rain,irrigation=generate()
    print(f"Generated {len(rain)} rainfall and {len(irrigation)} irrigation samples")
