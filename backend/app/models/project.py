from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    Float,
    DateTime,
    ForeignKey,
    JSON,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship
from app.database import Base


class ProjectTemplate(Base):
    __tablename__ = "project_templates"

    id = Column(Integer, primary_key=True, index=True)
    domain_id = Column(Integer, ForeignKey("domains.id", ondelete="RESTRICT"), nullable=False, index=True)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False)
    difficulty_level = Column(Integer, default=1, nullable=False)  # 1 to 4
    tier = Column(String(50), default="foundational", nullable=False)
    summary = Column(Text, nullable=False)
    problem_statement = Column(Text, nullable=False)
    prerequisites = Column(JSON, default=list, nullable=False)  # list of concept IDs
    milestones = Column(JSON, default=list, nullable=False)
    rubrics = Column(JSON, default=dict, nullable=False)
    defense_questions = Column(JSON, default=list, nullable=False)
    starter_files = Column(JSON, default=dict, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    test_suite_version = Column(String(32), default="v1.0.0", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    domain = relationship("Domain")
    student_projects = relationship("StudentProject", back_populates="template")


class StudentProject(Base):
    __tablename__ = "student_projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    template_id = Column(Integer, ForeignKey("project_templates.id", ondelete="RESTRICT"), nullable=False, index=True)
    status = Column(String(40), default="in_progress", nullable=False)  # in_progress, submitted, verified, archived
    current_milestone_index = Column(Integer, default=0, nullable=False)
    workspace_version = Column(Integer, default=1, nullable=False)
    workspace_manifest = Column(JSON, default=dict, nullable=False)  # {path: {"hash": sha256, "size": bytes}}
    rubric_scores = Column(JSON, default=dict, nullable=False)
    defense_submission = Column(JSON, default=dict, nullable=False)
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    user = relationship("User")
    template = relationship("ProjectTemplate", back_populates="student_projects")
    attempts = relationship("ProjectMilestoneAttempt", back_populates="student_project", cascade="all, delete-orphan")
    reviews = relationship("ProjectReview", back_populates="student_project", cascade="all, delete-orphan")
    credentials = relationship("ProjectCredential", back_populates="student_project")


class ProjectMilestoneAttempt(Base):
    __tablename__ = "project_milestone_attempts"

    id = Column(Integer, primary_key=True, index=True)
    student_project_id = Column(Integer, ForeignKey("student_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    milestone_index = Column(Integer, nullable=False)
    milestone_version = Column(Integer, nullable=False)
    test_suite_version = Column(String(32), nullable=False)
    milestone_type = Column(String(40), default="feature_implementation", nullable=False)  # feature_implementation, fault_repair
    passed = Column(Boolean, default=False, nullable=False)
    functional_score = Column(Float, default=0.0, nullable=False)
    rubric_score = Column(Float, default=0.0, nullable=False)
    hint_level_unlocked = Column(Integer, default=0, nullable=False)
    hint_disqualified_for_cui = Column(Boolean, default=False, nullable=False)
    defect_reproduced_pre_patch = Column(Boolean, default=False, nullable=False)
    defect_repaired_post_patch = Column(Boolean, default=False, nullable=False)
    is_infrastructure_failure = Column(Boolean, default=False, nullable=False)
    hidden_tests_passed = Column(Integer, default=0, nullable=False)
    hidden_tests_total = Column(Integer, default=0, nullable=False)
    test_output = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    student_project = relationship("StudentProject", back_populates="attempts")


class ProjectCUIEvidenceLedger(Base):
    __tablename__ = "project_cui_evidence_ledger"

    id = Column(Integer, primary_key=True, index=True)
    student_project_id = Column(Integer, ForeignKey("student_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    milestone_index = Column(Integer, nullable=False)
    milestone_version = Column(Integer, nullable=False)
    evidence_type = Column(String(40), nullable=False)  # transfer, debug
    milestone_attempt_id = Column(Integer, ForeignKey("project_milestone_attempts.id", ondelete="CASCADE"), nullable=False)
    task_key = Column(String(100), nullable=False, index=True)
    concept_id = Column(String(100), nullable=False, index=True)
    emitted_score = Column(Float, nullable=False)
    hint_level = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "student_project_id",
            "milestone_index",
            "milestone_version",
            "evidence_type",
            "concept_id",
            name="uq_project_cui_ledger_entry",
        ),
    )


class ProjectReview(Base):
    __tablename__ = "project_reviews"

    id = Column(Integer, primary_key=True, index=True)
    student_project_id = Column(Integer, ForeignKey("student_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    college_id = Column(Integer, ForeignKey("colleges.id", ondelete="SET NULL"), nullable=True, index=True)
    review_type = Column(String(40), default="PEER", nullable=False)  # PEER, FACULTY, ADMIN
    rubric_evaluation = Column(JSON, default=dict, nullable=False)
    comments = Column(Text, nullable=True)
    decision = Column(String(40), nullable=False)  # APPROVED, CHANGES_REQUESTED
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    student_project = relationship("StudentProject", back_populates="reviews")
    reviewer = relationship("User")
    college = relationship("College")


class ProjectCredential(Base):
    __tablename__ = "project_credentials"

    credential_id = Column(String(64), primary_key=True)  # URN UUID
    student_project_id = Column(Integer, ForeignKey("student_projects.id", ondelete="RESTRICT"), nullable=False, index=True)
    key_id = Column(String(32), nullable=False)
    project_template_version = Column(Integer, nullable=False)
    test_suite_version = Column(String(32), nullable=False)
    user_public_id = Column(String(64), nullable=False, index=True)
    evidence_digest = Column(String(64), nullable=False)
    test_results_digest = Column(String(64), nullable=False)
    rubric_evidence_digest = Column(String(64), nullable=False)
    defense_evidence_digest = Column(String(64), nullable=True)
    verification_tier = Column(String(40), nullable=False)
    canonical_payload = Column(Text, nullable=False)
    hmac_signature = Column(String(128), nullable=False)
    issued_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)

    student_project = relationship("StudentProject", back_populates="credentials")
    events = relationship(
        "ProjectCredentialEvent",
        back_populates="credential",
        cascade="all, delete-orphan",
        order_by="ProjectCredentialEvent.sequence_number",
    )


class ProjectCredentialEvent(Base):
    __tablename__ = "project_credential_events"

    id = Column(Integer, primary_key=True, index=True)
    credential_id = Column(String(64), ForeignKey("project_credentials.credential_id", ondelete="RESTRICT"), nullable=False, index=True)
    sequence_number = Column(Integer, nullable=False)
    event_type = Column(String(40), nullable=False)  # ISSUED, SUPERSEDED, REVOKED_KEY_COMPROMISE, REVOKED_PREREQ_LAPSE, REVOKED_USER_REQUEST, REVOKED_ACCOUNT_DELETED
    idempotency_key = Column(String(64), unique=True, nullable=False)
    actor_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    credential = relationship("ProjectCredential", back_populates="events")

    __table_args__ = (
        UniqueConstraint("credential_id", "sequence_number", name="uq_cred_sequence"),
    )
