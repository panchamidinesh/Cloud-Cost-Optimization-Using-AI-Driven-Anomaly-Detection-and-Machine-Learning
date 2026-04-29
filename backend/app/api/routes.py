from fastapi import APIRouter
from app.services.anomaly_service import detect_anomaly

router = APIRouter()

@router.post("/log")
def process_log(log: dict):
    result = detect_anomaly(log)
    return result