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
    from app.models.domain import Domain
    from app.models.user import User
    from app.models.plan import Plan


class CurriculumWeek(Base):
    __tablename__ = "curriculum_weeks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    domain_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("domains.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    week_number: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    goal: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), server_default="draft", default="draft", nullable=False)
    version: Mapped[int] = mapped_column(Integer, server_default="1", default=1, nullable=False)
    reviewer_note: Mapped[str | None] = mapped_column(Text, nullable=True)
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

    domain: Mapped["Domain"] = relationship("Domain")
    days: Mapped[list["CurriculumDay"]] = relationship(
        "CurriculumDay",
        back_populates="week",
        cascade="all, delete-orphan",
        order_by="CurriculumDay.day_number",
    )

    __table_args__ = (
        UniqueConstraint("domain_id", "week_number", "version", name="uq_curriculum_week_domain_num_ver"),
    )


class CurriculumDay(Base):
    __tablename__ = "curriculum_days"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    week_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("curriculum_weeks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    day_number: Mapped[int] = mapped_column(Integer, nullable=False)  # 1 to 7
    day_type: Mapped[str] = mapped_column(String(30), server_default="learn", default="learn", nullable=False)  # learn, project, revision
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    goal: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=150)
    prepare_items: Mapped[list[str]] = mapped_column(JSON, server_default="[]", default=list, nullable=False)
    recap_questions: Mapped[list[dict[str, Any]]] = mapped_column(JSON, server_default="[]", default=list, nullable=False)
    status: Mapped[str] = mapped_column(String(20), server_default="draft", default="draft", nullable=False)
    version: Mapped[int] = mapped_column(Integer, server_default="1", default=1, nullable=False)
    reviewer_note: Mapped[str | None] = mapped_column(Text, nullable=True)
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

    week: Mapped["CurriculumWeek"] = relationship("CurriculumWeek", back_populates="days")
    concepts: Mapped[list["Concept"]] = relationship(
        "Concept",
        back_populates="day",
        cascade="all, delete-orphan",
        order_by="Concept.order_index",
    )
    tasks: Mapped[list["DayTask"]] = relationship(
        "DayTask",
        back_populates="day",
        cascade="all, delete-orphan",
        order_by="DayTask.order_index",
    )

    __table_args__ = (
        UniqueConstraint("week_id", "day_number", name="uq_curriculum_day_week_num"),
    )


class Concept(Base):
    __tablename__ = "concepts"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)  # unique string ID e.g. "py_w1d1_variables"
    day_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("curriculum_days.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=8)  # <= 10 min
    is_core: Mapped[bool] = mapped_column(Boolean, server_default="1", default=True, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(20), server_default="basic", default="basic", nullable=False)
    tier: Mapped[str] = mapped_column(String(20), server_default="essential", default="essential", nullable=False)  # essential, standard, deep
    visual_needed: Mapped[bool] = mapped_column(Boolean, server_default="1", default=True, nullable=False)
    prerequisites: Mapped[list[str]] = mapped_column(JSON, server_default="[]", default=list, nullable=False)
    visual_waived: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    visual_waived_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    shared_from_concept_id: Mapped[str | None] = mapped_column(
        String(100),
        ForeignKey("concepts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    content_blocks: Mapped[list[dict[str, Any]]] = mapped_column(JSON, server_default="[]", default=list, nullable=False)
    status: Mapped[str] = mapped_column(String(20), server_default="draft", default="draft", nullable=False)
    version: Mapped[int] = mapped_column(Integer, server_default="1", default=1, nullable=False)
    reviewer_note: Mapped[str | None] = mapped_column(Text, nullable=True)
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

    day: Mapped["CurriculumDay"] = relationship("CurriculumDay", back_populates="concepts")
    shared_from: Mapped["Concept | None"] = relationship(
        "Concept",
        remote_side=[id],
        foreign_keys=[shared_from_concept_id],
    )
    quick_checks: Mapped[list["QuickCheckQuestion"]] = relationship(
        "QuickCheckQuestion",
        back_populates="concept",
        cascade="all, delete-orphan",
        order_by="QuickCheckQuestion.order_index",
    )


class QuickCheckQuestion(Base):
    __tablename__ = "quick_check_questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    concept_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey("concepts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question: Mapped[str] = mapped_column(Text, nullable=False)
    options: Mapped[list[str]] = mapped_column(JSON, nullable=False)  # 4 options
    correct_option_index: Mapped[int] = mapped_column(Integer, nullable=False)  # 0 to 3, server secret
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    concept: Mapped["Concept"] = relationship("Concept", back_populates="quick_checks")


class DayTask(Base):
    __tablename__ = "day_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    day_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("curriculum_days.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    task_key: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    task_type: Mapped[str] = mapped_column(String(30), nullable=False)  # predict_output, debug, write_code, short_explanation, mini_build
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    statement: Mapped[str] = mapped_column(Text, nullable=False)
    requires_concepts: Mapped[list[str]] = mapped_column(JSON, server_default="[]", default=list, nullable=False)
    verification_criteria: Mapped[str] = mapped_column(Text, nullable=False)
    reference_solution: Mapped[str] = mapped_column(Text, nullable=False)
    starter_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    expected_output: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    day: Mapped["CurriculumDay"] = relationship("CurriculumDay", back_populates="tasks")
    hints: Mapped[list["TaskHint"]] = relationship(
        "TaskHint",
        back_populates="task",
        cascade="all, delete-orphan",
        order_by="TaskHint.hint_level",
    )


class TaskHint(Base):
    __tablename__ = "task_hints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("day_tasks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    hint_level: Mapped[int] = mapped_column(Integer, nullable=False)  # 1, 2, 3
    content: Mapped[str] = mapped_column(Text, nullable=False)

    task: Mapped["DayTask"] = relationship("DayTask", back_populates="hints")

    __table_args__ = (
        UniqueConstraint("task_id", "hint_level", name="uq_task_hint_level"),
    )


class StudentDayProgress(Base):
    __tablename__ = "student_day_progress"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    plan_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("plans.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    day_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("curriculum_days.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(20), server_default="locked", default="locked", nullable=False)  # locked, available, in_progress, completed
    prep_completed: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    recap_score: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    concepts_completed: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    tasks_completed: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship("User")
    day: Mapped["CurriculumDay"] = relationship("CurriculumDay")

    __table_args__ = (
        UniqueConstraint("user_id", "day_id", name="uq_student_day_progress"),
    )


class StudentConceptProgress(Base):
    __tablename__ = "student_concept_progress"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    concept_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey("concepts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(20), server_default="not_started", default="not_started", nullable=False)  # not_started, in_progress, completed, needs_revision
    blocks_viewed: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    quick_check_attempts: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    quick_check_score: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship("User")
    concept: Mapped["Concept"] = relationship("Concept")

    __table_args__ = (
        UniqueConstraint("user_id", "concept_id", name="uq_student_concept_progress"),
    )


class StudentTaskAttempt(Base):
    __tablename__ = "student_task_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    task_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("day_tasks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    attempt_text: Mapped[str] = mapped_column(Text, nullable=False)  # >= 30 chars unlocks hint 1
    unlocked_hint_level: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)  # 0..3
    is_submitted: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    auto_grade_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    self_check_passed: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship("User")
    task: Mapped["DayTask"] = relationship("DayTask")

    __table_args__ = (
        UniqueConstraint("user_id", "task_id", name="uq_student_task_attempt"),
    )


class StudentReflection(Base):
    __tablename__ = "student_reflections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    day_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("curriculum_days.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    what_learned: Mapped[str] = mapped_column(Text, nullable=False)
    what_confused: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user: Mapped["User"] = relationship("User")
    day: Mapped["CurriculumDay"] = relationship("CurriculumDay")

    __table_args__ = (
        UniqueConstraint("user_id", "day_id", name="uq_student_reflection"),
    )


class StudentPilotFeedback(Base):
    """Daily/periodic pilot feedback across 9 required dimensions for 14-day college pilot."""
    __tablename__ = "student_pilot_feedback"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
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
    day_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("curriculum_days.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    lesson_clarity: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    topic_difficulty: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    practical_usefulness: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    task_difficulty: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    hints_quality: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    evaluation_feedback_quality: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    concept_confidence: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5

    technical_problems: Mapped[str | None] = mapped_column(Text, nullable=True)
    suggestions: Mapped[str | None] = mapped_column(Text, nullable=True)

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

    user: Mapped["User"] = relationship("User")
    domain: Mapped["Domain"] = relationship("Domain")
    day: Mapped["CurriculumDay"] = relationship("CurriculumDay")

    __table_args__ = (
        UniqueConstraint("user_id", "day_id", name="uq_student_pilot_day_feedback"),
    )


class StudentAttemptTaskSnapshot(Base):
    __tablename__ = "student_attempt_task_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    attempt_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("student_task_attempts.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    task_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("day_tasks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    original_task_key: Mapped[str] = mapped_column(String(100), nullable=False)
    original_title: Mapped[str] = mapped_column(String(200), nullable=False)
    original_task_type: Mapped[str] = mapped_column(String(50), nullable=False)
    original_statement: Mapped[str] = mapped_column(Text, nullable=False)
    original_starter_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    original_reference_solution: Mapped[str | None] = mapped_column(Text, nullable=True)
    original_expected_output: Mapped[str | None] = mapped_column(Text, nullable=True)
    original_verification_criteria: Mapped[str | None] = mapped_column(Text, nullable=True)
    snapshot_timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    attempt: Mapped["StudentTaskAttempt"] = relationship("StudentTaskAttempt")
    task: Mapped["DayTask"] = relationship("DayTask")


