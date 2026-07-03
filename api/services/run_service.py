import uuid
from typing import List, Optional

from sqlmodel import Session, select

from api.models.run import Run
from api.schemas.run import RunCreate


def create_run(session: Session, data: RunCreate) -> Run:
    # Store evaluator + threshold inside config JSONB
    config = data.config or {}
    config["evaluator"] = data.evaluator
    config["pass_threshold"] = data.pass_threshold

    run = Run(
        suite_id=data.suite_id,
        model_name=data.model_name,
        model_version=data.model_version,
        provider=data.provider,
        endpoint_url=data.endpoint_url,
        triggered_by=data.triggered_by,
        config=config,
        status="pending",
    )
    session.add(run)
    session.commit()
    session.refresh(run)
    return run


def get_run(session: Session, run_id: uuid.UUID) -> Optional[Run]:
    return session.get(Run, run_id)


def list_runs(session: Session, suite_id: Optional[uuid.UUID] = None) -> List[Run]:
    query = select(Run).order_by(Run.created_at.desc())
    if suite_id:
        query = query.where(Run.suite_id == suite_id)
    return session.exec(query).all()


def update_run_status(
    session: Session,
    run: Run,
    status: str,
    error_message: Optional[str] = None,
) -> Run:
    run.status = status
    if error_message:
        run.error_message = error_message
    session.add(run)
    session.commit()
    session.refresh(run)
    return run
