from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.college import College
    from app.models.domain import Domain


class CohortRequest(Base):
    __tablename__ = "cohort_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    college_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("colleges.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    domain_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("domains.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    duration_months: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    student_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    starting_level_distribution: Mapped[dict[str, Any]] = mapped_column(
        JSON, server_default="{}", default=dict, nullable=False
    )
    proposed_start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    approved_start_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(30), server_default="requested", default="requested", nullable=False, index=True
    )
    head_admin_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by_user_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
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

    college: Mapped["College"] = relationship("College")
    domain: Mapped["Domain"] = relationship("Domain")
    created_by: Mapped["User | None"] = relationship("User")
    checkpoints: Mapped[list["CohortCheckpoint"]] = relationship(
        "CohortCheckpoint",
        back_populates="cohort_request",
        cascade="all, delete-orphan",
        order_by="CohortCheckpoint.checkpoint_index",
    )


class CohortCheckpoint(Base):
    __tablename__ = "cohort_checkpoints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    cohort_request_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("cohort_requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    college_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("colleges.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    checkpoint_index: Mapped[int] = mapped_column(Integer, nullable=False)
    day_number: Mapped[int] = mapped_column(Integer, nullable=False)
    scheduled_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    status: Mapped[str] = mapped_column(
        String(20), server_default="scheduled", default="scheduled", nullable=False, index=True
    )
    mode: Mapped[str] = mapped_column(
        String(20), server_default="open_window", default="open_window", nullable=False
    )
    supervised_session_code: Mapped[str | None] = mapped_column(String(30), nullable=True, index=True)
    supervised_code_generated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reschedule_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    opened_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    approval_status: Mapped[str] = mapped_column(
        String(30), server_default="not_requested", default="not_requested", nullable=False, index=True
    )
    requested_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    request_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    head_admin_approval_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    window_duration_hours: Mapped[int] = mapped_column(Integer, server_default="4", default=4, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    cohort_request: Mapped["CohortRequest"] = relationship("CohortRequest", back_populates="checkpoints")
    college: Mapped["College"] = relationship("College")
