import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Result(SQLModel, table=True):
    __tablename__ = "results"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )
    # Nullable — mirrored results have no run or test case
    run_id: Optional[uuid.UUID] = Field(default=None, foreign_key="runs.id", index=True)
    test_case_id: Optional[uuid.UUID] = Field(default=None, foreign_key="test_cases.id", index=True)

    actual_output: Optional[str] = Field(default=None)
    score: float = Field(default=0.0)
    passed: bool = Field(default=False)
    evaluator: str
    reason: Optional[str] = Field(default=None)

    latency_ms: Optional[int] = Field(default=None)
    input_tokens: Optional[int] = Field(default=None)
    output_tokens: Optional[int] = Field(default=None)

    created_at: datetime = Field(default_factory=utcnow)
