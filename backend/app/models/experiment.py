from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ExperimentStatus(str):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

    @classmethod
    def choices(cls) -> tuple[str, ...]:
        return (cls.PENDING, cls.RUNNING, cls.COMPLETED, cls.FAILED)


class Experiment(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"))
    agent_id: Mapped[int] = mapped_column(ForeignKey("agentconfig.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(50), default=ExperimentStatus.PENDING)
    input_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    result: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    error: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    owner: Mapped["User"] = relationship(back_populates="experiments")
    agent: Mapped["AgentConfig"] = relationship(back_populates="experiments")


from app.models.agent import AgentConfig  # noqa: E402
from app.models.user import User  # noqa: E402
