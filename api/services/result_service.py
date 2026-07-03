import uuid
from typing import List

from sqlmodel import Session, select

from api.models.result import Result


def create_result(session: Session, result: Result) -> Result:
    session.add(result)
    session.commit()
    session.refresh(result)
    return result


def list_results_for_run(session: Session, run_id: uuid.UUID) -> List[Result]:
    return session.exec(
        select(Result)
        .where(Result.run_id == run_id)
        .order_by(Result.created_at.asc())
    ).all()
