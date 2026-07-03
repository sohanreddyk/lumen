import uuid
from datetime import datetime, timezone
from typing import List, Optional

from sqlmodel import Session, select

from api.models.suite import Suite
from api.schemas.suite import SuiteCreate, SuiteUpdate


def create_suite(session: Session, data: SuiteCreate) -> Suite:
    suite = Suite(name=data.name, description=data.description)
    session.add(suite)
    session.commit()
    session.refresh(suite)
    return suite


def list_suites(session: Session) -> List[Suite]:
    return session.exec(select(Suite).order_by(Suite.created_at.desc())).all()


def get_suite(session: Session, suite_id: uuid.UUID) -> Optional[Suite]:
    return session.get(Suite, suite_id)


def update_suite(
    session: Session, suite: Suite, data: SuiteUpdate
) -> Suite:
    if data.name is not None:
        suite.name = data.name
    if data.description is not None:
        suite.description = data.description
    suite.updated_at = datetime.now(timezone.utc)
    session.add(suite)
    session.commit()
    session.refresh(suite)
    return suite


def delete_suite(session: Session, suite: Suite) -> None:
    session.delete(suite)
    session.commit()
