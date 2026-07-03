import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from api.database import get_session
from api.schemas.suite import SuiteCreate, SuiteRead, SuiteUpdate
from api.services import suite_service

router = APIRouter(prefix="/api/suites", tags=["suites"])


@router.post("", response_model=SuiteRead, status_code=status.HTTP_201_CREATED)
def create_suite(data: SuiteCreate, session: Session = Depends(get_session)):
    return suite_service.create_suite(session, data)


@router.get("", response_model=List[SuiteRead])
def list_suites(session: Session = Depends(get_session)):
    return suite_service.list_suites(session)


@router.get("/{suite_id}", response_model=SuiteRead)
def get_suite(suite_id: uuid.UUID, session: Session = Depends(get_session)):
    suite = suite_service.get_suite(session, suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Suite not found")
    return suite


@router.patch("/{suite_id}", response_model=SuiteRead)
def update_suite(
    suite_id: uuid.UUID,
    data: SuiteUpdate,
    session: Session = Depends(get_session),
):
    suite = suite_service.get_suite(session, suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Suite not found")
    return suite_service.update_suite(session, suite, data)


@router.delete("/{suite_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_suite(suite_id: uuid.UUID, session: Session = Depends(get_session)):
    suite = suite_service.get_suite(session, suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Suite not found")
    suite_service.delete_suite(session, suite)
