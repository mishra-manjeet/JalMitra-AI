from pathlib import Path
import sys

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT.parent))
from ml.generate_dataset import generate

def train():
    csv = ROOT / "rainfall_synthetic.csv"
    if not csv.exists():
        generate()
    data = pd.read_csv(csv)
    x = data.drop(columns=["rainfall"])
    y = data["rainfall"]
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)
    model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
    model.fit(x_train, y_train)
    acc = accuracy_score(y_test, model.predict(x_test))
    model_dir = ROOT / "models"
    model_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_dir / "rainfall_model.joblib")
    print(f"Rainfall model trained. Accuracy: {acc:.3f}")

if __name__ == "__main__":
    train()
