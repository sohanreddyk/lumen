import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class RunCreate(BaseModel):
    suite_id: uuid.UUID
    model_name: str
    model_version: Optional[str] = None
    provider: str = "ollama"
    endpoint_url: str = "http://localhost:11434"
    triggered_by: str = "manual"
    evaluator: str = "exact_match"         # which evaluator to use
    pass_threshold: float = 0.5            # score >= this → passed
    config: Optional[Dict[str, Any]] = None


class RunRead(BaseModel):
    id: uuid.UUID
    suite_id: uuid.UUID
    model_name: str
    model_version: Optional[str]
    provider: str
    endpoint_url: str
    status: str
    triggered_by: str
    error_message: Optional[str]
    config: Optional[Dict[str, Any]]
    total_cases: Optional[int]
    passed_cases: Optional[int]
    avg_score: Optional[float]
    pass_rate: Optional[float]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


class RunSummary(BaseModel):
    run_id: uuid.UUID
    suite_id: uuid.UUID
    model_name: str
    status: str
    total_cases: Optional[int]
    passed_cases: Optional[int]
    avg_score: Optional[float]
    pass_rate: Optional[float]
    created_at: datetime

    model_config = {"from_attributes": True}
