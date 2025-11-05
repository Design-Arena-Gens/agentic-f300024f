from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class AgentFramework(str):
    CREWAI = "crewai"
    LANGCHAIN = "langchain"
    OPENAI = "openai"

    @classmethod
    def choices(cls) -> tuple[str, ...]:
        return (cls.CREWAI, cls.LANGCHAIN, cls.OPENAI)


class AgentConfig(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    framework: Mapped[str] = mapped_column(String(50), nullable=False)
    config: Mapped[dict] = mapped_column(JSON, nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    owner: Mapped["User"] = relationship(back_populates="agents")
    experiments: Mapped[list["Experiment"]] = relationship(
        back_populates="agent", cascade="all, delete-orphan"
    )


from app.models.experiment import Experiment  # noqa: E402
from app.models.user import User  # noqa: E402
