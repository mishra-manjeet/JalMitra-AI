import numpy as np
import pandas as pd
from pathlib import Path

def generate(n=5000, seed=42):
    rng = np.random.default_rng(seed)
    temperature = rng.normal(28, 6, n).clip(12, 45)
    humidity = rng.normal(68, 18, n).clip(20, 100)
    pressure = rng.normal(1008, 8, n).clip(980, 1030)
    wind = rng.normal(12, 7, n).clip(0, 45)
    clouds = rng.normal(50, 28, n).clip(0, 100)
    previous_rain = rng.gamma(2, 3, n).clip(0, 50)
    weather_score = (
        (humidity - 50) * 0.018
        + (clouds - 40) * 0.012
        + (1012 - pressure) * 0.012
        + previous_rain * 0.015
        - (temperature - 25) * 0.012
    )
    rain_prob = 1 / (1 + np.exp(-weather_score))
    rainfall = (rain_prob > rng.uniform(0.05, 0.95, n)).astype(int)

    frame = pd.DataFrame({
        "temperature": temperature,
        "humidity": humidity,
        "pressure": pressure,
        "wind_speed": wind,
        "cloud_cover": clouds,
        "previous_rainfall": previous_rain,
        "rainfall": rainfall,
    })
    path = Path(__file__).resolve().parent / "rainfall_synthetic.csv"
    frame.to_csv(path, index=False)
    return frame

if __name__ == "__main__":
    generate()
