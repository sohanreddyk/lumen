import uuid
from typing import List, Optional

from sqlmodel import Session, select

from api.models.alert import Alert


def create_alert(
    session: Session,
    run_id: uuid.UUID,
    suite_id: uuid.UUID,
    alert_type: str,
    severity: str,
    message: str,
) -> Alert:
    alert = Alert(
        run_id=run_id,
        suite_id=suite_id,
        alert_type=alert_type,
        severity=severity,
        message=message,
    )
    session.add(alert)
    session.commit()
    session.refresh(alert)
    return alert


def list_alerts(
    session: Session,
    suite_id: Optional[uuid.UUID] = None,
    unacknowledged_only: bool = False,
) -> List[Alert]:
    query = select(Alert).order_by(Alert.created_at.desc())
    if suite_id:
        query = query.where(Alert.suite_id == suite_id)
    if unacknowledged_only:
        query = query.where(Alert.acknowledged == False)  # noqa: E712
    return session.exec(query).all()


def acknowledge_alert(session: Session, alert_id: uuid.UUID) -> Optional[Alert]:
    alert = session.get(Alert, alert_id)
    if not alert:
        return None
    alert.acknowledged = True
    session.add(alert)
    session.commit()
    session.refresh(alert)
    return alert


def unacknowledged_count(session: Session) -> int:
    return len(list_alerts(session, unacknowledged_only=True))
