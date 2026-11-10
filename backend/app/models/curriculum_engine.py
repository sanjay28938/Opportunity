from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any
from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    JSON,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

if TYPE_CHECKING:
    from app.models.college import College
    from app.models.domain import Domain
    from app.models.user import User


class Program(Base):
    __tablename__ = "programs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)  # "BCA", "MCA"
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    total_years: Mapped[int] = mapped_column(Integer, nullable=False)  # BCA = 3, MCA = 2
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    settings: Mapped[list["CollegeProgramSetting"]] = relationship(
        "CollegeProgramSetting",
        back_populates="program",
        cascade="all, delete-orphan",
    )


class CollegeProgramSetting(Base):
    __tablename__ = "college_program_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    college_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("colleges.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    program_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("programs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # Default: BCA -> {"1": 4, "2": 3, "3": 2}, MCA -> {"1": 3, "2": 2}
    years_to_sets: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )
    # Default: BCA -> {"1": ["essential", "standard", "deep"], "2": ["essential", "standard"], "3": ["essential"]}
    tiers_by_year: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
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
        nullable=False,
    )

    college: Mapped["College"] = relationship("College")
    program: Mapped["Program"] = relationship("Program", back_populates="settings")

    __table_args__ = (
        UniqueConstraint("college_id", "program_id", name="uq_college_program_setting"),
    )


class CurriculumUnit(Base):
    __tablename__ = "curriculum_units"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    domain_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("domains.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    code: Mapped[str] = mapped_column(String(30), index=True, nullable=False)  # "U01", "U02", etc.
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    hours: Mapped[float] = mapped_column(Float, nullable=False, default=10.0)
    tier: Mapped[str] = mapped_column(String(20), nullable=False)  # "essential", "standard", "deep"
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    visuals: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_project: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    domain: Mapped["Domain"] = relationship("Domain")

    __table_args__ = (
        UniqueConstraint("domain_id", "code", name="uq_domain_unit_code"),
    )


class StudentPath(Base):
    __tablename__ = "student_paths"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    domain_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("domains.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    program_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("programs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    year_at_start: Mapped[int] = mapped_column(Integer, nullable=False)
    set_count: Mapped[int] = mapped_column(Integer, nullable=False)
    tiers: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)  # "active", "completed", "rolled_over"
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
        nullable=False,
    )

    student: Mapped["User"] = relationship("User")
    domain: Mapped["Domain"] = relationship("Domain")
    program: Mapped["Program"] = relationship("Program")
    path_sets: Mapped[list["StudentPathSet"]] = relationship(
        "StudentPathSet",
        back_populates="path",
        cascade="all, delete-orphan",
        order_by="StudentPathSet.set_number",
    )

    @property
    def sets(self) -> list["StudentPathSet"]:
        return self.path_sets


class StudentPathSet(Base):
    __tablename__ = "student_path_sets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    path_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("student_paths.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    set_number: Mapped[int] = mapped_column(Integer, nullable=False)  # 1 to N
    unit_ids: Mapped[list[int]] = mapped_column(JSON, default=list, nullable=False)
    hours: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    weekly_hours: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # hours / 26.0
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)  # "pending", "active", "completed"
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
        nullable=False,
    )

    path: Mapped["StudentPath"] = relationship("StudentPath", back_populates="path_sets")


class StudentUnitProgress(Base):
    __tablename__ = "student_unit_progress"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    unit_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("curriculum_units.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(30),
        default="not_started",
        nullable=False,
    )  # "not_started", "in_progress", "completed", "mastered_by_placement"
    score: Mapped[float | None] = mapped_column(Float, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    student: Mapped["User"] = relationship("User")
    unit: Mapped["CurriculumUnit"] = relationship("CurriculumUnit")

    __table_args__ = (
        UniqueConstraint("student_id", "unit_id", name="uq_student_unit_progress"),
    )
