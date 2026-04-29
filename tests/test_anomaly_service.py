from app.models.log_models import LogInput
from app.services.anomaly_service import service
from ml.utils.feature_engineering import FeaturePipeline


def test_detect_anomaly_returns_reason_and_extended_features() -> None:
    log = LogInput(
        message="Error connecting to DB",
        level="ERROR",
        source="worker",
        endpoint="/api/login",
        status_code=500,
        response_time=510.0,
    )
    result = service.detect_anomaly(log)
    assert result.status in {"normal", "anomaly"}
    assert isinstance(result.reason, str)
    assert len(result.features) == 8


def test_pipeline_tracks_endpoint_hits() -> None:
    pipeline = FeaturePipeline()
    base_log = {
        "message": "x",
        "level": "INFO",
        "source": "test",
        "endpoint": "/api/search",
        "status_code": 200,
        "response_time": 30,
        "timestamp": "2026-01-01T10:00:00",
    }
    first = pipeline.extract_feature_record(base_log)
    second = pipeline.extract_feature_record(base_log)
    assert first["endpoint_recent_hits"] == 0.0
    assert second["endpoint_recent_hits"] >= 1.0
