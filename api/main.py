import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

import api.models  # noqa: F401
from api.database import create_db_and_tables
from api.routers import suites, test_cases, runs, results, analysis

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

app.include_router(suites.router)
app.include_router(test_cases.router)
app.include_router(runs.router)
app.include_router(results.router)
app.include_router(analysis.router)


@app.get("/healthz", tags=["ops"])
def healthz():
    return {"status": "ok"}


@app.get("/readyz", tags=["ops"])
def readyz():
    return {"status": "ready"}
