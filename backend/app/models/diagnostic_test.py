from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.domain import Domain
    from app.models.question import Question, TestSet


class DiagnosticTest(Base):
    __tablename__ = "diagnostic_tests"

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
    test_set_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("test_sets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    random_seed: Mapped[int] = mapped_column(Integer, nullable=False)
    total_questions: Mapped[int] = mapped_column(Integer, server_default="30", default=30, nullable=False)
    time_limit_minutes: Mapped[int] = mapped_column(Integer, server_default="30", default=30, nullable=False)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_completed: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    score: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    percentage: Mapped[float] = mapped_column(Float, server_default="0.0", default=0.0, nullable=False)
    starting_level: Mapped[str | None] = mapped_column(String(30), nullable=True)
    score_basic: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    score_intermediate: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    score_advanced: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    tab_switch_count: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    skill_scores: Mapped[dict[str, Any]] = mapped_column(JSON, server_default="{}", default=dict, nullable=False)
    question_order: Mapped[list[int]] = mapped_column(JSON, server_default="[]", default=list, nullable=False)
    shuffled_data: Mapped[dict[str, Any]] = mapped_column(JSON, server_default="{}", default=dict, nullable=False)

    user: Mapped["User"] = relationship("User")
    domain: Mapped["Domain"] = relationship("Domain")
    test_set: Mapped["TestSet"] = relationship("TestSet")
    answers: Mapped[list["TestAnswer"]] = relationship(
        "TestAnswer",
        back_populates="test",
        cascade="all, delete-orphan",
    )


class TestAnswer(Base):
    __test__ = False
    __tablename__ = "test_answers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    test_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("diagnostic_tests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    selected_answer: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_correct: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    time_spent_seconds: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    test: Mapped["DiagnosticTest"] = relationship("DiagnosticTest", back_populates="answers")
    question: Mapped["Question"] = relationship("Question")
