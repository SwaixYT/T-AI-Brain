from datetime import datetime
from pydantic import BaseModel, Field

from app.models import ApprovalStatus, TaskStatus


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    instruction: str = Field(min_length=1, max_length=20_000)


class TaskRead(BaseModel):
    id: str
    title: str
    instruction: str
    status: TaskStatus
    result: str | None
    error: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ApprovalCreate(BaseModel):
    action: str = Field(min_length=1, max_length=200)
    details: str = Field(min_length=1, max_length=10_000)


class ApprovalDecision(BaseModel):
    note: str | None = Field(default=None, max_length=2_000)


class ApprovalRead(BaseModel):
    id: str
    action: str
    details: str
    status: ApprovalStatus
    decision_note: str | None
    created_at: datetime
    decided_at: datetime | None

    model_config = {"from_attributes": True}
