import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from api.database import get_session
from api.schemas.result import ResultRead
from api.services import result_service, run_service

router = APIRouter(prefix="/api/runs", tags=["results"])


@router.get("/{run_id}/results", response_model=List[ResultRead])
def get_run_results(run_id: uuid.UUID, session: Session = Depends(get_session)):
    run = run_service.get_run(session, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return result_service.list_results_for_run(session, run_id)
