import joblib
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from generate_dataset import generate

ROOT=Path(__file__).resolve().parent
def train():
    path=ROOT/"irrigation_synthetic.csv"
    if not path.exists(): generate()
    data=pd.read_csv(path)
    x=data.drop(columns=["recommendation"]); y=data["recommendation"]
    xt,xv,yt,yv=train_test_split(x,y,test_size=.2,random_state=42,stratify=y)
    categorical=["crop_type","soil_type"]
    numeric=[c for c in x.columns if c not in categorical]
    model=Pipeline([("encode",ColumnTransformer([("cat",OneHotEncoder(handle_unknown="ignore"),categorical),("num","passthrough",numeric)])),("forest",RandomForestClassifier(n_estimators=180,random_state=42,class_weight="balanced",n_jobs=-1))])
    model.fit(xt,yt)
    acc=accuracy_score(yv,model.predict(xv))
    models=ROOT/"models"; models.mkdir(exist_ok=True)
    joblib.dump(model,models/"irrigation_model.joblib")
    joblib.dump({"categorical":categorical,"numeric":numeric},models/"irrigation_encoder.joblib")
    print(f"Irrigation model trained. Accuracy: {acc:.3f}")

if __name__=="__main__": train()
