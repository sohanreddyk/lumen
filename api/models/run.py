import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Run(SQLModel, table=True):
    __tablename__ = "runs"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )
    suite_id: uuid.UUID = Field(foreign_key="suites.id", index=True)

    # Model / provider info
    model_name: str                          # e.g. llama3.2:1b
    model_version: Optional[str] = Field(default=None)   # e.g. v1, v2
    provider: str = Field(default="ollama") # ollama / openai / anthropic
    endpoint_url: str = Field(default="http://localhost:11434")

    # Lifecycle
    status: str = Field(default="pending")  # pending/running/completed/failed
    triggered_by: str = Field(default="manual")  # manual / schedule / api
    error_message: Optional[str] = Field(default=None)

    # Evaluator config + thresholds stored as JSONB
    config: Optional[Dict[str, Any]] = Field(
        default=None,
        sa_column=Column("config", JSONB),
    )

    # Aggregate results (filled in after run completes)
    total_cases: Optional[int] = Field(default=None)
    passed_cases: Optional[int] = Field(default=None)
    avg_score: Optional[float] = Field(default=None)
    pass_rate: Optional[float] = Field(default=None)

    started_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=utcnow)
