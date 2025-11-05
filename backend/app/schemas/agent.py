from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.models.agent import AgentFramework


class AgentBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=255)
    framework: str = Field(..., pattern="^(crewai|langchain|openai)$")
    config: dict[str, Any]

    @field_validator("framework")
    @classmethod
    def validate_framework(cls, v: str) -> str:
        if v.lower() not in AgentFramework.choices():
            raise ValueError("Unsupported framework")
        return v.lower()


class AgentCreate(AgentBase):
    pass


class AgentUpdate(BaseModel):
    name: str | None = Field(None, min_length=3, max_length=255)
    config: dict[str, Any] | None = None


class AgentRead(AgentBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
