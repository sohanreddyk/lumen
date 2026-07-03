import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class TestCaseCreate(BaseModel):
    input_prompt: str
    expected_output: Optional[str] = None
    rubric: Optional[str] = None
    difficulty: Optional[str] = "medium"
    tags: Optional[List[str]] = None
    metadata_: Optional[Dict[str, Any]] = None


class TestCaseRead(BaseModel):
    id: uuid.UUID
    suite_id: uuid.UUID
    input_prompt: str
    expected_output: Optional[str]
    rubric: Optional[str]
    difficulty: Optional[str]
    tags: Optional[List[str]]
    metadata_: Optional[Dict[str, Any]]
    created_at: datetime

    model_config = {"from_attributes": True}
