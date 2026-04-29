from ml.inference.predict import predict
from ml.utils.feature_engineering import extract_features

def detect_anomaly(log):
    features = extract_features(log)
    result = predict(features)
    
    return {
        "status": result,
        "features": features
    }