import uuid
from datetime import datetime

from pydantic import BaseModel


class AlertRead(BaseModel):
    id: uuid.UUID
    run_id: uuid.UUID
    suite_id: uuid.UUID
    alert_type: str
    severity: str
    message: str
    acknowledged: bool
    created_at: datetime

    model_config = {"from_attributes": True}
