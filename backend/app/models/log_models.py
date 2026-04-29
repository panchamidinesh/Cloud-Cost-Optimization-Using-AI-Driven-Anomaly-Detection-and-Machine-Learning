"""Pydantic models for API payloads and responses."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class LogInput(BaseModel):
    """Single log payload accepted by anomaly detection endpoint."""

    message: str = Field(..., min_length=1)
    level: Literal["DEBUG", "INFO", "WARN", "ERROR", "CRITICAL"]
    source: str = Field(default="unknown", min_length=1)
    endpoint: str = Field(default="/", min_length=1)
    status_code: int = Field(default=200, ge=100, le=599)
    response_time: float = Field(default=0.0, ge=0.0)
    request_size: int = Field(default=0, ge=0)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class DetectionResult(BaseModel):
    """API response containing model prediction and metadata."""

    status: Literal["anomaly", "normal"]
    score: float
    reason: str
    features: list[float]
