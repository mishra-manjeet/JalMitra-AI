from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

ROOT = Path(__file__).resolve().parent

def train(n=6000, seed=42):
    rng = np.random.default_rng(seed)
    crops = ["Rice", "Wheat", "Maize", "Potato", "Mustard", "Sugarcane"]
    stages = ["Sowing", "Germination", "Tillering", "Flowering", "Grain Filling", "Harvesting"]
    soils = ["Sandy", "Clay", "Loamy", "Silty"]
    crop = rng.choice(crops, n)
    stage = rng.choice(stages, n)
    soil = rng.choice(soils, n)
    moisture = rng.normal(30, 12, n).clip(5, 60)
    rain_prob = rng.integers(0, 101, n)
    rain_amount = rng.gamma(2, 4, n).clip(0, 40)
    temperature = rng.normal(29, 7, n).clip(12, 45)

    labels = []
    for i in range(n):
        if rain_prob[i] >= 90 and rain_amount[i] >= 8:
            labels.append("WAIT")
        elif moisture[i] < 25 and rain_prob[i] < 70:
            labels.append("IRRIGATE NOW")
        else:
            labels.append("MONITOR")

    data = pd.DataFrame({
        "crop": crop, "stage": stage, "soil": soil, "moisture": moisture,
        "rain_probability": rain_prob, "rainfall_amount": rain_amount,
        "temperature": temperature, "label": labels,
    })
    x = data.drop(columns=["label"])
    y = data["label"]
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=seed)
    categorical = ["crop", "stage", "soil"]
    numeric = ["moisture", "rain_probability", "rainfall_amount", "temperature"]
    preprocess = ColumnTransformer([
        ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical),
        ("numeric", "passthrough", numeric),
    ])
    model = Pipeline([
        ("preprocess", preprocess),
        ("classifier", RandomForestClassifier(n_estimators=120, random_state=seed, class_weight="balanced")),
    ])
    model.fit(x_train, y_train)
    acc = accuracy_score(y_test, model.predict(x_test))
    model_dir = ROOT / "models"
    model_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_dir / "irrigation_model.joblib")
    print(f"Irrigation model trained. Accuracy: {acc:.3f}")

if __name__ == "__main__":
    train()
