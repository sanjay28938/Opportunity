from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

if TYPE_CHECKING:
    from app.models.college import College
    from app.models.domain import Domain
    from app.models.user import User

ADMISSION_STATUS_PENDING = "PENDING_APPROVAL"
ADMISSION_STATUS_APPROVED = "APPROVED"
ADMISSION_STATUS_REJECTED = "REJECTED"
ADMISSION_STATUS_SUSPENDED = "SUSPENDED"

VALID_ADMISSION_STATUSES = frozenset(
    {
        ADMISSION_STATUS_PENDING,
        ADMISSION_STATUS_APPROVED,
        ADMISSION_STATUS_REJECTED,
        ADMISSION_STATUS_SUSPENDED,
    }
)


class StudentAdmissionApplication(Base):
    """Authoritative student admission review record tying registration inputs to Head Admin verification."""

    __tablename__ = "student_admission_applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    submitted_full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    submitted_email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    university_registration_number: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    submitted_college_code: Mapped[str] = mapped_column(String(30), nullable=False, index=True)

    status: Mapped[str] = mapped_column(
        String(30),
        default=ADMISSION_STATUS_PENDING,
        server_default=ADMISSION_STATUS_PENDING,
        nullable=False,
        index=True,
    )
    assigned_college_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("colleges.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    reviewed_by_user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    decision_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    validation_note: Mapped[str | None] = mapped_column(Text, nullable=True)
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

    student: Mapped["User"] = relationship("User", foreign_keys=[user_id])
    assigned_college: Mapped["College | None"] = relationship("College", foreign_keys=[assigned_college_id])
    reviewed_by: Mapped["User | None"] = relationship("User", foreign_keys=[reviewed_by_user_id])


class CollegeDomainAccess(Base):
    """Per-college domain enablement controlled exclusively by Head Admin."""

    __tablename__ = "college_domain_access"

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
    is_enabled: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="1",
        nullable=False,
    )
    updated_by_user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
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
    updated_by: Mapped["User | None"] = relationship("User")

    __table_args__ = (
        UniqueConstraint("college_id", "domain_id", name="uq_college_domain_access"),
    )


class CollegeLearningSetRelease(Base):
    """Per-college, per-domain learning set release state (unlocked | locked | scheduled)."""

    __tablename__ = "college_learning_set_releases"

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
    set_number: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        default="locked",
        server_default="locked",
        nullable=False,
        index=True,
    )  # unlocked | locked | scheduled
    scheduled_release_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    released_by_user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    released_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    college: Mapped["College"] = relationship("College")
    domain: Mapped["Domain"] = relationship("Domain")
    released_by: Mapped["User | None"] = relationship("User")

    __table_args__ = (
        UniqueConstraint("college_id", "domain_id", "set_number", name="uq_college_domain_set_release"),
    )
