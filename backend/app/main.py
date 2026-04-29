from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(title="AI Log Anomaly Detection")

app.include_router(router)