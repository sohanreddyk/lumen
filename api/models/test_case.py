import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlmodel import Field, SQLModel
from sqlalchemy import String


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class TestCase(SQLModel, table=True):
    __tablename__ = "test_cases"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )
    suite_id: uuid.UUID = Field(foreign_key="suites.id", index=True)
    input_prompt: str
    expected_output: Optional[str] = Field(default=None)
    rubric: Optional[str] = Field(default=None)
    difficulty: Optional[str] = Field(default="medium")  # easy / medium / hard
    tags: Optional[List[str]] = Field(
        default=None,
        sa_column=Column(ARRAY(String)),
    )
    metadata_: Optional[Dict[str, Any]] = Field(
        default=None,
        sa_column=Column("metadata", JSONB),
    )
    created_at: datetime = Field(default_factory=utcnow)
