import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from api.database import get_session
from api.schemas.run import RunCreate, RunRead
from api.services import run_service, suite_service

router = APIRouter(prefix="/api/runs", tags=["runs"])


@router.post("", response_model=RunRead, status_code=status.HTTP_201_CREATED)
def create_run(data: RunCreate, session: Session = Depends(get_session)):
    # Validate suite exists
    suite = suite_service.get_suite(session, data.suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Suite not found")
    run = run_service.create_run(session, data)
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
