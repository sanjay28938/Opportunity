from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, desc, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

if TYPE_CHECKING:
    from app.models.profile import Profile
    from app.models.plan import Plan
    from app.models.college import College


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(30), default="student", nullable=False)
    university_registration_number: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        index=True,
    )
    admission_status: Mapped[str] = mapped_column(
        String(30),
        default="APPROVED",
        server_default="APPROVED",
        nullable=False,
        index=True,
    )
    college_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("colleges.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    consent_given: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_timestamp: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    must_change_password: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    college: Mapped["College | None"] = relationship("College", back_populates="users")
    profile: Mapped["Profile | None"] = relationship(
        "Profile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    plans: Mapped[list["Plan"]] = relationship(
        "Plan",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="desc(Plan.created_at)",
    )

    @property
    def college_name(self) -> str | None:
        return self.college.name if self.college else None
