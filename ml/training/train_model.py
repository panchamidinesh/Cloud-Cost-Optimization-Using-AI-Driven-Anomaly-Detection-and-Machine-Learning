import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib

df = pd.read_csv("data/processed/logs.csv")

model = IsolationForest(contamination=0.05)
model.fit(df)

joblib.dump(model, "ml/models/isolation_forest.pkl")