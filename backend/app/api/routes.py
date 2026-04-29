"""API routes for log anomaly detection."""

import logging

from fastapi import APIRouter, HTTPException, status

from backend.app.models.log_models import DetectionResult, LogInput
from backend.app.services.anomaly_service import service

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/log", response_model=DetectionResult)
def process_log(log: LogInput) -> DetectionResult:
    """Validate input log and return anomaly result."""

    try:
        logger.info("Received log for detection", extra={"source": log.source, "level": log.level})
        result = service.detect_anomaly(log)
        logger.info("Detection completed", extra={"status": result.status, "score": result.score})
        return result
    except Exception as exc:  # noqa: BLE001
        logger.exception("Anomaly detection failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Anomaly detection failed: {exc}",
        ) from exc
