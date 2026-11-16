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
    from app.models.user import User
    from app.models.curriculum import Concept


class ConceptUnderstandingRecord(Base):
    """Aggregate understanding summary and CUI for a student on a specific concept."""
    __tablename__ = "concept_understanding_records"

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

    # 4 Evidence Vector Latest Validated Scores (None = unavailable / not yet attempted)
    transfer_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    debug_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    prediction_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    retention_score: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Composite Understanding Index (0.0 to 1.0, None if insufficient evidence)
    cui: Mapped[float | None] = mapped_column(Float, nullable=True, index=True)

    # Mastery Lifecycle: NOT_STARTED, STRUGGLING, PROVISIONAL_COMPETENT, VERIFIED_MASTERED
    mastery_status: Mapped[str] = mapped_column(
        String(30),
        server_default="NOT_STARTED",
        default="NOT_STARTED",
        nullable=False,
    )

    # Active Pedagogy Tier: beginner, intermediate, advanced, master
    active_pedagogy_tier: Mapped[str] = mapped_column(
        String(20),
        server_default="intermediate",
        default="intermediate",
        nullable=False,
    )

    last_evaluated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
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
    concept: Mapped["Concept"] = relationship("Concept")

    __table_args__ = (
        UniqueConstraint("user_id", "concept_id", name="uq_user_concept_understanding"),
    )


class UnderstandingAttemptHistory(Base):
    """Historical record of every individual assessment attempt across all vectors."""
    __tablename__ = "understanding_attempt_history"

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

    # Vector type: transfer, debug, prediction, retention
    attempt_type: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    score: Mapped[float] = mapped_column(Float, nullable=False)  # 0.0 to 1.0
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    submission_payload: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    feedback_details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    attempted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    user: Mapped["User"] = relationship("User")
    concept: Mapped["Concept"] = relationship("Concept")


class StudentMisconceptionLog(Base):
    """Detailed log of detected student cognitive traps and their resolution."""
    __tablename__ = "student_misconceptions"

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

    misconception_code: Mapped[str] = mapped_column(String(60), index=True, nullable=False)
    # Certainty: definitive (AST/exact rule), probable (multi-signal), ambiguous
    certainty: Mapped[str] = mapped_column(String(20), server_default="probable", default="probable", nullable=False)
    code_snippet: Mapped[str | None] = mapped_column(Text, nullable=True)
    was_resolved: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    resolution_attempts: Mapped[int] = mapped_column(Integer, server_default="1", default=1, nullable=False)

    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship("User")
    concept: Mapped["Concept"] = relationship("Concept")


class SpacedReviewItem(Base):
    """Spaced repetition queue item with interval adaptation based on recall performance."""
    __tablename__ = "spaced_review_items"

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

    due_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    interval_days: Mapped[int] = mapped_column(Integer, default=3, nullable=False)  # 3 -> 7 -> 21 days
    repetition_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Status: PENDING, DUE, COMPLETED
    status: Mapped[str] = mapped_column(String(20), server_default="PENDING", default="PENDING", nullable=False, index=True)
    last_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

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
    concept: Mapped["Concept"] = relationship("Concept")

    __table_args__ = (
        UniqueConstraint("user_id", "concept_id", "repetition_number", name="uq_user_concept_repetition"),
    )


class StudentUnderstandingFeedback(Base):
    """Micro-pulse student understanding feedback for measuring the 80% satisfaction goal."""
    __tablename__ = "student_understanding_feedback"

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

    clarity_rating: Mapped[int] = mapped_column(Integer, nullable=False)  # 1 to 5 stars
    feedback_choice: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
    )  # helped_understand, still_confused, need_simpler_explanation, need_visual_example, need_practical_example
    preferred_tier: Mapped[str] = mapped_column(
        String(20),
        server_default="intermediate",
        default="intermediate",
        nullable=False,
    )
    open_comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user: Mapped["User"] = relationship("User")
    concept: Mapped["Concept"] = relationship("Concept")
