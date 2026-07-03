import uuid
from typing import List, Optional

from sqlmodel import Session, select

from api.models.test_case import TestCase
from api.schemas.test_case import TestCaseCreate


def create_test_case(
    session: Session, suite_id: uuid.UUID, data: TestCaseCreate
) -> TestCase:
    tc = TestCase(
        suite_id=suite_id,
        input_prompt=data.input_prompt,
        expected_output=data.expected_output,
        rubric=data.rubric,
        difficulty=data.difficulty,
        tags=data.tags,
        metadata_=data.metadata_,
    )
    session.add(tc)
    session.commit()
    session.refresh(tc)
    return tc


def list_test_cases(session: Session, suite_id: uuid.UUID) -> List[TestCase]:
    return session.exec(
        select(TestCase)
        .where(TestCase.suite_id == suite_id)
        .order_by(TestCase.created_at.asc())
    ).all()


def get_test_case(session: Session, tc_id: uuid.UUID) -> Optional[TestCase]:
    return session.get(TestCase, tc_id)


def delete_test_case(session: Session, tc: TestCase) -> None:
    session.delete(tc)
    session.commit()
