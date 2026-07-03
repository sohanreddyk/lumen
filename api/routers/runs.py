import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import Session

from api.database import get_session
from api.schemas.run import RunCreate, RunRead
from api.services import run_service, suite_service, result_service
from worker.celery_app import celery_app

router = APIRouter(prefix="/api/runs", tags=["runs"])


class RunSummary(BaseModel):
    run_id: uuid.UUID
    suite_id: uuid.UUID
    model_name: str
    status: str
    total_cases: Optional[int]
    passed_cases: Optional[int]
    avg_score: Optional[float]
    pass_rate: Optional[float]
    evaluator: Optional[str]
    created_at: str
    started_at: Optional[str]
    completed_at: Optional[str]
    duration_seconds: Optional[float]


@router.post("", response_model=RunRead, status_code=status.HTTP_201_CREATED)
def create_run(data: RunCreate, session: Session = Depends(get_session)):
    suite = suite_service.get_suite(session, data.suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Suite not found")

    run = run_service.create_run(session, data)

    celery_app.send_task(
        "worker.tasks.execute_eval_run",
        args=[str(run.id)],
    )

    return run


@router.get("", response_model=List[RunRead])
def list_runs(
    suite_id: Optional[uuid.UUID] = None,
    session: Session = Depends(get_session),
):
    return run_service.list_runs(session, suite_id=suite_id)


@router.get("/{run_id}", response_model=RunRead)
def get_run(run_id: uuid.UUID, session: Session = Depends(get_session)):
    run = run_service.get_run(session, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@router.get("/{run_id}/summary", response_model=RunSummary)
def get_run_summary(run_id: uuid.UUID, session: Session = Depends(get_session)):
    """Compact summary of a run — useful for dashboards and notifications."""
    run = run_service.get_run(session, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    duration = None
    if run.started_at and run.completed_at:
        duration = (run.completed_at - run.started_at).total_seconds()

    config = run.config or {}

    return RunSummary(
        run_id=run.id,
        suite_id=run.suite_id,
        model_name=run.model_name,
        status=run.status,
        total_cases=run.total_cases,
        passed_cases=run.passed_cases,
        avg_score=run.avg_score,
        pass_rate=run.pass_rate,
        evaluator=config.get("evaluator"),
        created_at=run.created_at.isoformat(),
        started_at=run.started_at.isoformat() if run.started_at else None,
        completed_at=run.completed_at.isoformat() if run.completed_at else None,
        duration_seconds=duration,
    )
