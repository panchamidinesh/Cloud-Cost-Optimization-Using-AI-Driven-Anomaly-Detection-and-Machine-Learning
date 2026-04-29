"""Business service for anomaly detection."""

from __future__ import annotations

from dataclasses import dataclass, field

from backend.app.core.config import get_settings
from backend.app.models.log_models import DetectionResult, LogInput
from ml.inference.predict import InferenceEngine
from ml.utils.feature_engineering import FeaturePipeline


@dataclass
class AnomalyService:
    """Service orchestrating feature extraction and model inference."""

    engine: InferenceEngine
    feature_pipeline: FeaturePipeline = field(default_factory=FeaturePipeline)

    def detect_anomaly(self, log: LogInput) -> DetectionResult:
        """Return model prediction payload for one log record."""

        features = self.feature_pipeline.extract_features(log.model_dump())
        label, score, reason = self.engine.predict(features)
        return DetectionResult(status=label, score=score, reason=reason, features=features)


settings = get_settings()
service = AnomalyService(engine=InferenceEngine(settings.model_path))
