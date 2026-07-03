import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

import api.models  # noqa: F401
from api.database import create_db_and_tables
from api.routers import suites, test_cases, runs, results, analysis, alerts, mirror
from metrics.prometheus import api_requests_total, api_request_duration_seconds

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s — %(message)s",
)
logger = logging.getLogger("lumen")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Lumen API...")
    create_db_and_tables()
    logger.info("Database tables ready.")
    yield
    logger.info("Shutting down Lumen API.")


app = FastAPI(
    title="Lumen",
    description="Distributed AI Evaluation & Reliability Platform",
    version="0.1.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start

    path = request.url.path
    for segment in path.split("/"):
        try:
            import uuid
            uuid.UUID(segment)
            path = path.replace(segment, "{id}")
        except ValueError:
            pass

    api_requests_total.labels(
        method=request.method,
        path=path,
        status=str(response.status_code),
    ).inc()
    api_request_duration_seconds.labels(
        method=request.method,
        path=path,
    ).observe(duration)

    return response


app.include_router(suites.router)
app.include_router(test_cases.router)
app.include_router(runs.router)
app.include_router(results.router)
app.include_router(analysis.router)
app.include_router(alerts.router)
app.include_router(mirror.router)


@app.get("/healthz", tags=["ops"])
def healthz():
    return {"status": "ok"}


@app.get("/readyz", tags=["ops"])
def readyz():
    return {"status": "ready"}


@app.get("/metrics", tags=["ops"], include_in_schema=False)
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )
