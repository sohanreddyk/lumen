import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Alert(SQLModel, table=True):
    __tablename__ = "alerts"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )
    run_id: uuid.UUID = Field(foreign_key="runs.id", index=True)
    suite_id: uuid.UUID = Field(foreign_key="suites.id", index=True)

    alert_type: str   # pass_rate_drop / regression_detected / eval_failed
    severity: str     # info / warning / critical
    message: str
    acknowledged: bool = Field(default=False)
    created_at: datetime = Field(default_factory=utcnow)
