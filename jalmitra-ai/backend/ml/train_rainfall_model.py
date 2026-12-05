import joblib
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from generate_dataset import generate

ROOT=Path(__file__).resolve().parent
def train():
    rain_path=ROOT/"rainfall_synthetic.csv"
    if not rain_path.exists(): generate()
    data=pd.read_csv(rain_path)
    x=data.drop(columns=["rainfall","zone","rain_probability"])
    y=data["rainfall"]
    xt,xv,yt,yv=train_test_split(x,y,test_size=.2,random_state=42,stratify=y)
    model=RandomForestClassifier(n_estimators=160,random_state=42,class_weight="balanced",n_jobs=-1)
    model.fit(xt,yt)
    acc=accuracy_score(yv,model.predict(xv))
    models=ROOT/"models"; models.mkdir(exist_ok=True)
    joblib.dump(model,models/"rainfall_model.joblib")
    joblib.dump(list(x.columns),models/"rainfall_features.joblib")
    print(f"Rainfall model trained. Accuracy: {acc:.3f}")

if __name__=="__main__": train()
