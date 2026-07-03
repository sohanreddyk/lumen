import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from api.database import get_session
from api.schemas.test_case import TestCaseCreate, TestCaseRead
from api.services import suite_service, test_case_service

router = APIRouter(tags=["test_cases"])


@router.post(
    "/api/suites/{suite_id}/test-cases",
    response_model=TestCaseRead,
    status_code=status.HTTP_201_CREATED,
)
def create_test_case(
    suite_id: uuid.UUID,
    data: TestCaseCreate,
    session: Session = Depends(get_session),
):
    suite = suite_service.get_suite(session, suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Suite not found")
    return test_case_service.create_test_case(session, suite_id, data)


@router.get(
    "/api/suites/{suite_id}/test-cases",
    response_model=List[TestCaseRead],
)
def list_test_cases(
    suite_id: uuid.UUID,
    session: Session = Depends(get_session),
):
    suite = suite_service.get_suite(session, suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Suite not found")
    return test_case_service.list_test_cases(session, suite_id)


@router.delete(
    "/api/test-cases/{tc_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_test_case(
    tc_id: uuid.UUID,
    session: Session = Depends(get_session),
):
    tc = test_case_service.get_test_case(session, tc_id)
    if not tc:
        raise HTTPException(status_code=404, detail="Test case not found")
    test_case_service.delete_test_case(session, tc)
