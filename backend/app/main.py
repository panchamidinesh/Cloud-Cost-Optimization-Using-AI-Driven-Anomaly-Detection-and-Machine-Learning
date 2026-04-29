"""FastAPI entrypoint and app wiring."""

import logging

from fastapi import FastAPI, Request
from backend.app.api.routes import router

from backend.app.core.config import get_settings

settings = get_settings()

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

app = FastAPI(title=settings.app_name)
app.include_router(router, prefix=settings.api_prefix)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log request path and response status code."""

    logger = logging.getLogger("app.request")
    logger.info("Incoming request", extra={"method": request.method, "path": request.url.path})
    response = await call_next(request)
    logger.info("Completed request", extra={"status_code": response.status_code})
    return response
