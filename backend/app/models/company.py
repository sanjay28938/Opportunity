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
    from app.models.domain import Domain
    from app.models.college import College


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    website: Mapped[str] = mapped_column(String(255), nullable=False)
    industry: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    logo_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_by_user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    is_verified: Mapped[bool] = mapped_column(Boolean, server_default="1", default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    created_by: Mapped["User | None"] = relationship("User")
    job_postings: Mapped[list["JobPosting"]] = relationship(
        "JobPosting",
        back_populates="company",
        cascade="all, delete-orphan",
    )


class JobPosting(Base):
    __tablename__ = "job_postings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    domain_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("domains.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    required_skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    minimum_cui: Mapped[float] = mapped_column(Float, server_default="0.75", default=0.75, nullable=False)
    minimum_completed_projects: Mapped[int] = mapped_column(Integer, server_default="1", default=1, nullable=False)
    requires_verified_credentials: Mapped[bool] = mapped_column(Boolean, server_default="1", default=True, nullable=False)
    status: Mapped[str] = mapped_column(String(30), server_default="active", default="active", nullable=False, index=True)
    location: Mapped[str] = mapped_column(String(100), default="Remote / Hybrid", nullable=False)
    employment_type: Mapped[str] = mapped_column(String(40), default="full_time", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    company: Mapped["Company"] = relationship("Company", back_populates="job_postings")
    domain: Mapped["Domain | None"] = relationship("Domain")
    applications: Mapped[list["CandidateApplication"]] = relationship(
        "CandidateApplication",
        back_populates="job_posting",
        cascade="all, delete-orphan",
    )


class CandidateApplication(Base):
    __tablename__ = "candidate_applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    job_posting_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("job_postings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(30),
        server_default="applied",
        default="applied",
        nullable=False,
        index=True,
    )  # applied, reviewing, shortlisted, rejected, hired
    cover_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    student_cui_snapshot: Mapped[float | None] = mapped_column(Float, nullable=True)
    verified_credentials_count_snapshot: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    applied_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    job_posting: Mapped["JobPosting"] = relationship("JobPosting", back_populates="applications")
    user: Mapped["User"] = relationship("User")

    __table_args__ = (
        UniqueConstraint("job_posting_id", "user_id", name="uq_job_user_application"),
    )


class CandidateInvitation(Base):
    __tablename__ = "candidate_invitations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_posting_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("job_postings.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    student_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(30),
        server_default="pending",
        default="pending",
        nullable=False,
        index=True,
    )  # pending, accepted, declined, expired
    invitation_message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    company: Mapped["Company"] = relationship("Company")
    job_posting: Mapped["JobPosting | None"] = relationship("JobPosting")
    student: Mapped["User"] = relationship("User")


class HRAccessRequest(Base):
    __tablename__ = "hr_access_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    company_name: Mapped[str] = mapped_column(String(150), nullable=False)
    hr_name: Mapped[str] = mapped_column(String(100), nullable=False)
    official_email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    contact_phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    company_website: Mapped[str | None] = mapped_column(String(255), nullable=True)
    industry: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(30), server_default="pending", default="pending", nullable=False, index=True)  # pending, approved, rejected
    admin_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by_admin_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    user: Mapped["User"] = relationship("User", foreign_keys=[user_id])
    reviewed_by: Mapped["User | None"] = relationship("User", foreign_keys=[reviewed_by_admin_id])


class RecruitmentRequest(Base):
    __tablename__ = "recruitment_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    hr_user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)  # Full JD text
    location: Mapped[str] = mapped_column(String(100), default="Remote / Hybrid", nullable=False)
    employment_type: Mapped[str] = mapped_column(String(40), default="full_time", nullable=False)
    deadline: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # College Scope: "specific" vs "all"
    college_scope: Mapped[str] = mapped_column(String(20), server_default="all", default="all", nullable=False)
    target_college_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("colleges.id", ondelete="SET NULL"), nullable=True, index=True)

    domain_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("domains.id", ondelete="SET NULL"), nullable=True, index=True)

    # AI Extracted Requirements
    required_skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    optional_skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    tools_technologies: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    responsibilities: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    experience_requirements: Mapped[str] = mapped_column(String(150), default="Entry-Level / Fresher", nullable=False)
    education_requirements: Mapped[str] = mapped_column(String(150), default="Bachelor's in CS / IT / Related", nullable=False)
    keywords: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    matching_threshold: Mapped[float] = mapped_column(Float, server_default="50.0", default=50.0, nullable=False)
    status: Mapped[str] = mapped_column(String(30), server_default="active", default="active", nullable=False, index=True)  # active, closed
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

    company: Mapped["Company"] = relationship("Company")
    hr_user: Mapped["User"] = relationship("User", foreign_keys=[hr_user_id])
    target_college: Mapped["College | None"] = relationship("College")
    domain: Mapped["Domain | None"] = relationship("Domain")
    shortlists: Mapped[list["RecruitmentShortlist"]] = relationship("RecruitmentShortlist", back_populates="recruitment_request", cascade="all, delete-orphan")


class RecruitmentShortlist(Base):
    __tablename__ = "recruitment_shortlists"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    recruitment_request_id: Mapped[int] = mapped_column(Integer, ForeignKey("recruitment_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    company_id: Mapped[int] = mapped_column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    submitted_by_hr_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(30), server_default="pending_admin_approval", default="pending_admin_approval", nullable=False, index=True)  # pending_admin_approval, approved, rejected
    admin_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by_admin_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    recruitment_request: Mapped["RecruitmentRequest"] = relationship("RecruitmentRequest", back_populates="shortlists")
    company: Mapped["Company"] = relationship("Company")
    submitted_by: Mapped["User"] = relationship("User", foreign_keys=[submitted_by_hr_id])
    reviewed_by: Mapped["User | None"] = relationship("User", foreign_keys=[reviewed_by_admin_id])
    candidates: Mapped[list["ShortlistCandidate"]] = relationship("ShortlistCandidate", back_populates="shortlist", cascade="all, delete-orphan")


class ShortlistCandidate(Base):
    __tablename__ = "shortlist_candidates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    shortlist_id: Mapped[int] = mapped_column(Integer, ForeignKey("recruitment_shortlists.id", ondelete="CASCADE"), nullable=False, index=True)
    recruitment_request_id: Mapped[int] = mapped_column(Integer, ForeignKey("recruitment_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    match_score: Mapped[float] = mapped_column(Float, nullable=False)
    matched_skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    missing_skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    relevant_projects: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    match_reasons: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    added_by: Mapped[str] = mapped_column(String(20), server_default="hr", default="hr", nullable=False)  # hr or admin
    status: Mapped[str] = mapped_column(String(30), server_default="proposed", default="proposed", nullable=False, index=True)  # proposed, approved, removed
    student_consent: Mapped[str] = mapped_column(String(20), server_default="granted", default="granted", nullable=False)  # pending, granted, declined
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    shortlist: Mapped["RecruitmentShortlist"] = relationship("RecruitmentShortlist", back_populates="candidates")
    student: Mapped["User"] = relationship("User", foreign_keys=[student_id])
    recruitment_request: Mapped["RecruitmentRequest"] = relationship("RecruitmentRequest")


class RecruitmentAssessment(Base):
    __tablename__ = "recruitment_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    recruitment_request_id: Mapped[int] = mapped_column(Integer, ForeignKey("recruitment_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    company_id: Mapped[int] = mapped_column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    created_by_hr_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    external_url: Mapped[str] = mapped_column(String(500), nullable=False)
    instructions: Mapped[str] = mapped_column(Text, nullable=False)
    deadline: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    recruitment_request: Mapped["RecruitmentRequest"] = relationship("RecruitmentRequest")
    company: Mapped["Company"] = relationship("Company")
    created_by_hr: Mapped["User"] = relationship("User", foreign_keys=[created_by_hr_id])
    invites: Mapped[list["CandidateAssessmentInvite"]] = relationship("CandidateAssessmentInvite", back_populates="assessment", cascade="all, delete-orphan")


class CandidateAssessmentInvite(Base):
    __tablename__ = "candidate_assessment_invites"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    assessment_id: Mapped[int] = mapped_column(Integer, ForeignKey("recruitment_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(30), server_default="invited", default="invited", nullable=False, index=True)  # invited, completed
    invited_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    assessment: Mapped["RecruitmentAssessment"] = relationship("RecruitmentAssessment", back_populates="invites")
    student: Mapped["User"] = relationship("User", foreign_keys=[student_id])


class RecruitmentInterview(Base):
    __tablename__ = "recruitment_interviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    recruitment_request_id: Mapped[int] = mapped_column(Integer, ForeignKey("recruitment_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    company_id: Mapped[int] = mapped_column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheduled_by_hr_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    round_title: Mapped[str] = mapped_column(String(150), nullable=False)
    interview_date: Mapped[str] = mapped_column(String(50), nullable=False)
    interview_time: Mapped[str] = mapped_column(String(50), nullable=False)
    mode: Mapped[str] = mapped_column(String(20), server_default="online", default="online", nullable=False)  # online, offline
    meeting_link_or_location: Mapped[str] = mapped_column(String(500), nullable=False)
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(30), server_default="scheduled", default="scheduled", nullable=False, index=True)  # scheduled, rescheduled, cancelled, completed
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

    recruitment_request: Mapped["RecruitmentRequest"] = relationship("RecruitmentRequest")
    company: Mapped["Company"] = relationship("Company")
    student: Mapped["User"] = relationship("User", foreign_keys=[student_id])
    scheduled_by_hr: Mapped["User"] = relationship("User", foreign_keys=[scheduled_by_hr_id])


class StudentRecruitmentPreparation(Base):
    __tablename__ = "student_recruitment_preparations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    recruitment_request_id: Mapped[int] = mapped_column(Integer, ForeignKey("recruitment_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    roadmap: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    tailored_resume: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    resume_approved_by_student: Mapped[bool] = mapped_column(Boolean, server_default="0", default=False, nullable=False)
    checklist_state: Mapped[dict[str, bool]] = mapped_column(JSON, default=dict, nullable=False)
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

    student: Mapped["User"] = relationship("User", foreign_keys=[student_id])
    recruitment_request: Mapped["RecruitmentRequest"] = relationship("RecruitmentRequest")

    __table_args__ = (
        UniqueConstraint("student_id", "recruitment_request_id", name="uq_student_recruitment_prep"),
    )


class StudentRecruitmentTopicProgress(Base):
    __tablename__ = "student_recruitment_topic_progress"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    recruitment_request_id: Mapped[int] = mapped_column(Integer, ForeignKey("recruitment_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    topic_key: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(30), server_default="not_started", default="not_started", nullable=False)  # not_started, in_progress, completed
    practice_score: Mapped[float] = mapped_column(Float, server_default="0.0", default=0.0, nullable=False)
    attempts_count: Mapped[int] = mapped_column(Integer, server_default="0", default=0, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_attempted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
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

    student: Mapped["User"] = relationship("User", foreign_keys=[student_id])
    recruitment_request: Mapped["RecruitmentRequest"] = relationship("RecruitmentRequest")

    __table_args__ = (
        UniqueConstraint("student_id", "recruitment_request_id", "topic_key", name="uq_student_topic_progress"),
    )


class StudentRecruitmentMockInterview(Base):
    __tablename__ = "student_recruitment_mock_interviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    recruitment_request_id: Mapped[int] = mapped_column(Integer, ForeignKey("recruitment_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    round_type: Mapped[str] = mapped_column(String(50), nullable=False)  # technical, scenario, project_defense, hr
    status: Mapped[str] = mapped_column(String(30), server_default="in_progress", default="in_progress", nullable=False)  # in_progress, completed
    questions: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    answers: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    evaluations: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    total_score: Mapped[float] = mapped_column(Float, server_default="0.0", default=0.0, nullable=False)
    overall_feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    student: Mapped["User"] = relationship("User", foreign_keys=[student_id])
    recruitment_request: Mapped["RecruitmentRequest"] = relationship("RecruitmentRequest")


