from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class Profile(Base):
    __tablename__ = "profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    college_name: Mapped[str] = mapped_column(String(200), nullable=False)
    course: Mapped[str] = mapped_column(String(100), nullable=False)
    year_of_study: Mapped[int] = mapped_column(Integer, nullable=False)
    skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    interests: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    target_role: Mapped[str] = mapped_column(String(50), nullable=False)
    domain_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("domains.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    duration_months: Mapped[int] = mapped_column(Integer, server_default="3", default=3, nullable=False)
    degree_duration_years: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)
    current_semester: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    self_rated_skills: Mapped[list[dict[str, Any]]] = mapped_column(JSON, server_default="[]", default=list, nullable=False)
    hours_per_week: Mapped[int] = mapped_column(Integer, nullable=False)
    short_goal: Mapped[str | None] = mapped_column(String(300), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user: Mapped["User"] = relationship("User", back_populates="profile")
    domain: Mapped["Domain | None"] = relationship("Domain")
