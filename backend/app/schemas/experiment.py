from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.models.experiment import ExperimentStatus


class ExperimentBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=255)
    agent_id: int
    input_payload: dict[str, Any] | None = None


class ExperimentCreate(ExperimentBase):
    pass


class ExperimentRead(ExperimentBase):
    id: int
    status: str
    result: dict[str, Any] | None = None
    error: str | None = None
    owner_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ExperimentUpdate(BaseModel):
    status: str | None = None
    result: dict[str, Any] | None = None
    error: str | None = None

    @property
    def status_valid(self) -> bool:
        if self.status is None:
            return True
        return self.status in ExperimentStatus.choices()
