"""Model training module for Isolation Forest anomaly detector."""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest

from ml.utils.feature_engineering import FEATURE_NAMES, FeaturePipeline


def build_training_frame(input_csv: str) -> pd.DataFrame:
    """Load raw logs CSV and convert to behavior-aware training features."""

    raw_logs = pd.read_csv(input_csv)
    pipeline = FeaturePipeline()
    vectors = [pipeline.extract_features(record) for record in raw_logs.to_dict(orient="records")]
    return pd.DataFrame(vectors, columns=FEATURE_NAMES)


def train_and_save_model(input_csv: str, model_output_path: str, contamination: float = 0.05) -> None:
    """Train Isolation Forest and persist model artifact."""

    frame = build_training_frame(input_csv)
    model = IsolationForest(contamination=contamination, random_state=42)
    model.fit(frame)

    output_path = Path(model_output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_path)


if __name__ == "__main__":
    train_and_save_model("data/processed/logs.csv", "ml/models/isolation_forest.pkl")
