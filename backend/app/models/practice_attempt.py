from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy import DateTime, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.plan import PlanStep


class PracticeAttempt(Base):
    __tablename__ = "practice_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    plan_step_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("plan_steps.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    problem_index: Mapped[int] = mapped_column(Integer, nullable=False)
    attempt_text: Mapped[str] = mapped_column(Text, nullable=False)
    hint_level_used: Mapped[int] = mapped_column(Integer, nullable=False)  # 0 to 4
    hint_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user: Mapped["User"] = relationship("User")
    plan_step: Mapped["PlanStep"] = relationship("PlanStep")
