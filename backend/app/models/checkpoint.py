from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.plan import Plan


class CheckpointAttempt(Base):
    __tablename__ = "checkpoint_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    plan_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("plans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    checkpoint_index: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    phase_name: Mapped[str] = mapped_column(String(150), nullable=False)
    total_questions: Mapped[int] = mapped_column(Integer, server_default="10", default=10, nullable=False)
    score: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    percentage: Mapped[float] = mapped_column(Float, server_default="0.0", default=0.0, nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    answers_json: Mapped[dict[str, Any]] = mapped_column(JSON, server_default="{}", default=dict, nullable=False)
    weak_concepts: Mapped[list[str]] = mapped_column(JSON, server_default="[]", default=list, nullable=False)
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user: Mapped["User"] = relationship("User")
    plan: Mapped["Plan"] = relationship("Plan")
