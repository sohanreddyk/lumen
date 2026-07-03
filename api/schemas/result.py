import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ResultRead(BaseModel):
    id: uuid.UUID
    run_id: uuid.UUID
    test_case_id: uuid.UUID
    actual_output: Optional[str]
    score: float
    passed: bool
    evaluator: str
    reason: Optional[str]
    latency_ms: Optional[int]
    input_tokens: Optional[int]
    output_tokens: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}
