import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from api.database import get_session
from api.schemas.alert import AlertRead
from api.services import alert_service

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("", response_model=List[AlertRead])
def list_alerts(
    suite_id: Optional[uuid.UUID] = None,
    unacknowledged_only: bool = False,
    session: Session = Depends(get_session),
):
    return alert_service.list_alerts(session, suite_id=suite_id, unacknowledged_only=unacknowledged_only)


@router.get("/count")
def alert_count(session: Session = Depends(get_session)):
    return {"unacknowledged": alert_service.unacknowledged_count(session)}


@router.patch("/{alert_id}/acknowledge", response_model=AlertRead)
def acknowledge_alert(
    alert_id: uuid.UUID,
    session: Session = Depends(get_session),
):
    alert = alert_service.acknowledge_alert(session, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert
