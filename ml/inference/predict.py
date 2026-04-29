"""Inference helpers for anomaly prediction."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np

from ml.utils.feature_engineering import FEATURE_NAMES


class InferenceEngine:
    """Loads a model once and performs anomaly predictions."""

    def __init__(self, model_path: str) -> None:
        self._model_path = Path(model_path)
        self._model: Any = joblib.load(self._model_path)

    def predict(self, features: list[float]) -> tuple[str, float, str]:
        """Predict anomaly class, anomaly score, and a likely feature-based reason."""

        prediction = self._model.predict([features])[0]
        raw_score = float(self._model.decision_function(np.array([features]))[0])
        label = "anomaly" if prediction == -1 else "normal"

        dominant_idx = int(np.argmax(np.abs(np.array(features, dtype=float))))
        reason = f"highest signal: {FEATURE_NAMES[dominant_idx]}={features[dominant_idx]:.2f}"
        return label, raw_score, reason
