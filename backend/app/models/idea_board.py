from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any
from sqlalchemy import (
    Boolean,
    DateTime,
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
    from app.models.user import User


class BoardIdea(Base):
    __tablename__ = "board_ideas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    author_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    college_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("colleges.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    problem: Mapped[str] = mapped_column(Text, nullable=False)
    # help_needed stored as JSON: {"skills": list[str], "roles": list[str]}
    help_needed: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        server_default='{"skills": [], "roles": []}',
        default=lambda: {"skills": [], "roles": []},
        nullable=False,
    )
    stage: Mapped[str] = mapped_column(String(50), default="concept", nullable=False)
    tags: Mapped[list[str]] = mapped_column(
        JSON,
        server_default="[]",
        default=list,
        nullable=False,
    )
    display_nickname: Mapped[str] = mapped_column(String(100), nullable=False)
    reveal_name: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="open", nullable=False)  # open, closed, archived, hidden
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    author: Mapped["User"] = relationship("User", foreign_keys=[author_id])
    college: Mapped["College"] = relationship("College", foreign_keys=[college_id])
    reactions: Mapped[list["BoardReaction"]] = relationship(
        "BoardReaction",
        back_populates="idea",
        cascade="all, delete-orphan",
    )
    comments: Mapped[list["BoardComment"]] = relationship(
        "BoardComment",
        back_populates="idea",
        cascade="all, delete-orphan",
        order_by="BoardComment.created_at.asc()",
    )
    join_requests: Mapped[list["BoardJoinRequest"]] = relationship(
        "BoardJoinRequest",
        back_populates="idea",
        cascade="all, delete-orphan",
    )
    team_members: Mapped[list["BoardTeamMember"]] = relationship(
        "BoardTeamMember",
        back_populates="idea",
        cascade="all, delete-orphan",
    )
    team_space: Mapped["BoardTeamSpace | None"] = relationship(
        "BoardTeamSpace",
        back_populates="idea",
        uselist=False,
        cascade="all, delete-orphan",
    )
    updates: Mapped[list["BoardUpdate"]] = relationship(
        "BoardUpdate",
        back_populates="idea",
        cascade="all, delete-orphan",
        order_by="BoardUpdate.created_at.desc()",
    )


class BoardReaction(Base):
    __tablename__ = "board_reactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    idea_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("board_ideas.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # type must be one of: "great_idea", "i_can_help", "needs_a_closer_look"
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint("idea_id", "user_id", "type", name="uq_board_reaction_idea_user_type"),
    )

    idea: Mapped["BoardIdea"] = relationship("BoardIdea", back_populates="reactions")
    user: Mapped["User"] = relationship("User")


class BoardComment(Base):
    __tablename__ = "board_comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    idea_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("board_ideas.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_helpful: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="visible", nullable=False)  # visible, hidden
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    idea: Mapped["BoardIdea"] = relationship("BoardIdea", back_populates="comments")
    author: Mapped["User"] = relationship("User")


class BoardJoinRequest(Base):
    __tablename__ = "board_join_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    idea_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("board_ideas.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    requester_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    skill_offered: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False)  # pending, accepted, declined, cancelled
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    idea: Mapped["BoardIdea"] = relationship("BoardIdea", back_populates="join_requests")
    requester: Mapped["User"] = relationship("User")


class BoardTeamMember(Base):
    __tablename__ = "board_team_members"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    idea_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("board_ideas.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(String(50), default="member", nullable=False)  # owner, member
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint("idea_id", "user_id", name="uq_board_team_member_idea_user"),
    )

    idea: Mapped["BoardIdea"] = relationship("BoardIdea", back_populates="team_members")
    user: Mapped["User"] = relationship("User")


class BoardTeamSpace(Base):
    __tablename__ = "board_team_spaces"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    idea_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("board_ideas.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    links: Mapped[list[dict[str, str]]] = mapped_column(
        JSON,
        server_default="[]",
        default=list,
        nullable=False,
    )
    updated_by_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    idea: Mapped["BoardIdea"] = relationship("BoardIdea", back_populates="team_space")
    updated_by: Mapped["User | None"] = relationship("User")


class BoardUpdate(Base):
    __tablename__ = "board_updates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    idea_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("board_ideas.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    author_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    idea: Mapped["BoardIdea"] = relationship("BoardIdea", back_populates="updates")
    author: Mapped["User"] = relationship("User")


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    reporter_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    college_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("colleges.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    target_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # idea, comment, update
    target_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    reason: Mapped[str] = mapped_column(String(100), nullable=False)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False, index=True)  # pending, actioned, dismissed
    action_taken: Mapped[str | None] = mapped_column(String(100), nullable=True)
    reviewed_by_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    reporter: Mapped["User"] = relationship("User", foreign_keys=[reporter_id])
    college: Mapped["College"] = relationship("College", foreign_keys=[college_id])
    reviewed_by: Mapped["User | None"] = relationship("User", foreign_keys=[reviewed_by_id])
