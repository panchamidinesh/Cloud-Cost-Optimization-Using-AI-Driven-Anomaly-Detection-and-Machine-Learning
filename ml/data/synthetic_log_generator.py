"""Synthetic log generator with realistic anomalous behavior patterns."""

from __future__ import annotations

import random
from datetime import datetime, timedelta

import pandas as pd


ENDPOINTS = ["/api/login", "/api/orders", "/api/profile", "/api/search"]


def generate_synthetic_logs(count: int = 1000, seed: int = 42) -> pd.DataFrame:
    """Generate logs including spikes, failure bursts, and endpoint latency regressions."""

    random.seed(seed)
    now = datetime.utcnow()
    rows: list[dict[str, object]] = []

    for i in range(count):
        endpoint = random.choice(ENDPOINTS)
        timestamp = now + timedelta(seconds=i)
        status_code = random.choice([200, 200, 200, 201, 404, 500])
        response_time = random.uniform(20, 400)

        if 300 <= i < 380:
            endpoint = "/api/login"
        if 500 <= i < 580:
            status_code = random.choice([401, 403, 429, 500])
            endpoint = "/api/login"
        if 700 <= i < 760 and endpoint == "/api/orders":
            response_time = random.uniform(1200, 2600)

        rows.append(
            {
                "message": f"request {i}",
                "level": "ERROR" if status_code >= 500 else "INFO",
                "source": "gateway",
                "endpoint": endpoint,
                "status_code": status_code,
                "response_time": round(response_time, 2),
                "request_size": random.randint(128, 4096),
                "timestamp": timestamp.isoformat(),
            }
        )

    return pd.DataFrame(rows)

if __name__ == "__main__":
    df = generate_synthetic_logs(count=1000)
    
    import os
    os.makedirs("data/processed", exist_ok=True)
    
    df.to_csv("data/processed/logs.csv", index=False)
    print("Dataset generated at data/processed/logs.csv")
