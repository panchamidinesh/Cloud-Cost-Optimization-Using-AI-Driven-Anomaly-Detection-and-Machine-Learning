"""Feature extraction utilities used by both training and inference."""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Deque, Mapping

LEVEL_TO_INT: dict[str, int] = {"DEBUG": 0, "INFO": 1, "WARN": 2, "ERROR": 3, "CRITICAL": 4}
FEATURE_NAMES: list[str] = [
    "message_length",
    "severity_norm",
    "source_length",
    "hour_of_day",
    "endpoint_recent_hits",
    "endpoint_error_rate",
    "global_burst_count",
    "endpoint_avg_latency",
]


@dataclass
class SlidingWindowState:
    """In-memory state for time-aware and behavior-aware feature calculations."""

    window_seconds: int = 300
    endpoint_events: dict[str, Deque[dict[str, Any]]] = field(default_factory=lambda: defaultdict(deque))
    global_timestamps: Deque[datetime] = field(default_factory=deque)

    def _trim(self, now: datetime) -> None:
        threshold = now - timedelta(seconds=self.window_seconds)
        while self.global_timestamps and self.global_timestamps[0] < threshold:
            self.global_timestamps.popleft()

        for endpoint in list(self.endpoint_events.keys()):
            queue = self.endpoint_events[endpoint]
            while queue and queue[0]["timestamp"] < threshold:
                queue.popleft()
            if not queue:
                del self.endpoint_events[endpoint]


class FeaturePipeline:
    """Shared feature pipeline for both model training and online inference."""

    def __init__(self, state: SlidingWindowState | None = None) -> None:
        self._state = state or SlidingWindowState()

    def extract_feature_record(self, log: Mapping[str, Any]) -> dict[str, float]:
        """Build a named feature dictionary and update sliding window state."""

        timestamp = _to_datetime(log.get("timestamp", datetime.utcnow()))
        endpoint = str(log.get("endpoint", "unknown"))
        status_code = int(log.get("status_code", 200))
        response_time = float(log.get("response_time", 0.0))

        self._state._trim(timestamp)
        endpoint_queue = self._state.endpoint_events.get(endpoint, deque())

        recent_hits = len(endpoint_queue)
        endpoint_errors = sum(1 for event in endpoint_queue if event["status_code"] >= 400)
        error_rate = float(endpoint_errors / recent_hits) if recent_hits else 0.0
        burst_count = len(self._state.global_timestamps)
        avg_latency = (
            sum(float(event["response_time"]) for event in endpoint_queue) / recent_hits if recent_hits else response_time
        )

        level = str(log.get("level", "INFO")).upper()
        severity = LEVEL_TO_INT.get(level, LEVEL_TO_INT["INFO"])
        message = str(log.get("message", ""))
        source = str(log.get("source", "unknown"))

        self._state.global_timestamps.append(timestamp)
        self._state.endpoint_events[endpoint].append(
            {"timestamp": timestamp, "status_code": status_code, "response_time": response_time}
        )

        return {
            "message_length": float(len(message)),
            "severity_norm": float(severity) / 4.0,
            "source_length": float(len(source)),
            "hour_of_day": float(timestamp.hour),
            "endpoint_recent_hits": float(recent_hits),
            "endpoint_error_rate": float(error_rate),
            "global_burst_count": float(burst_count),
            "endpoint_avg_latency": float(avg_latency),
        }

    def extract_features(self, log: Mapping[str, Any]) -> list[float]:
        """Build vector in stable FEATURE_NAMES order."""

        feature_record = self.extract_feature_record(log)
        return [feature_record[name] for name in FEATURE_NAMES]


def extract_features(log: Mapping[str, Any], pipeline: FeaturePipeline | None = None) -> list[float]:
    """Backward-compatible helper for extracting model input features."""

    active_pipeline = pipeline or FeaturePipeline()
    return active_pipeline.extract_features(log)


def _to_datetime(raw_timestamp: Any) -> datetime:
    if isinstance(raw_timestamp, datetime):
        return raw_timestamp
    return datetime.fromisoformat(str(raw_timestamp))
