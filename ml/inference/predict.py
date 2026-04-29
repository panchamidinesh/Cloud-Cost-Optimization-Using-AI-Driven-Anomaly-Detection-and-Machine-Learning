import joblib
import numpy as np

model = joblib.load("ml/models/isolation_forest.pkl")

def predict(features):
    pred = model.predict([features])
    return "anomaly" if pred[0] == -1 else "normal"