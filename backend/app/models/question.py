from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, JSON, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

if TYPE_CHECKING:
    from app.models.domain import Domain, Skill


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    domain_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("domains.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    skill_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("skills.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    pattern: Mapped[str] = mapped_column(String(30), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(20), nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    options: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    correct_answer: Mapped[str] = mapped_column(String(255), nullable=False)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), server_default="draft", default="draft", nullable=False, index=True)
    reviewer_note: Mapped[str | None] = mapped_column(
        String(255),
        server_default="NEEDS HUMAN REVIEW",
        default="NEEDS HUMAN REVIEW",
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    domain: Mapped["Domain"] = relationship("Domain")
    skill: Mapped["Skill"] = relationship("Skill")


class TestSet(Base):
    __test__ = False
    __tablename__ = "test_sets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    domain_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("domains.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    version: Mapped[int] = mapped_column(Integer, server_default="1", default=1, nullable=False)
    status: Mapped[str] = mapped_column(String(20), server_default="draft", default="draft", nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    domain: Mapped["Domain"] = relationship("Domain")
    set_questions: Mapped[list["TestSetQuestion"]] = relationship(
        "TestSetQuestion",
        back_populates="test_set",
        cascade="all, delete-orphan",
        order_by="TestSetQuestion.position",
    )


class TestSetQuestion(Base):
    __test__ = False
    __tablename__ = "test_set_questions"
    __table_args__ = (
        UniqueConstraint("test_set_id", "position", name="uq_test_set_position"),
        UniqueConstraint("test_set_id", "question_id", name="uq_test_set_question"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    test_set_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("test_sets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)

    test_set: Mapped["TestSet"] = relationship("TestSet", back_populates="set_questions")
    question: Mapped["Question"] = relationship("Question")
