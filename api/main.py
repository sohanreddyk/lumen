import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.database import create_db_and_tables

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


@app.get("/healthz", tags=["ops"])
def healthz():
    return {"status": "ok"}


@app.get("/readyz", tags=["ops"])
def readyz():
    return {"status": "ready"}
