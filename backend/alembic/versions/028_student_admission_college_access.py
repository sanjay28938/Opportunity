"""Student Admission, College Access & Learning Set Releases

Revision ID: 028_student_admission_college_access
Revises: 027_batch_f_refresh_and_reset_tokens
Create Date: 2026-12-13

Additive schema changes only:
- users.university_registration_number (nullable String(64), indexed)
- users.admission_status (String(30), server_default='APPROVED', indexed) so
  existing approved/seeded accounts and tests remain intact while new signups
  enter as 'PENDING_APPROVAL'.
- student_admission_applications table
- college_domain_access table
- college_learning_set_releases table
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "028_student_admission_college_access"
down_revision: Union[str, None] = "027_batch_f_refresh_and_reset_tokens"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(sa.Column("university_registration_number", sa.String(length=64), nullable=True))
        batch_op.add_column(
            sa.Column(
                "admission_status",
                sa.String(length=30),
                server_default="APPROVED",
                nullable=False,
            )
        )
        batch_op.create_index("ix_users_university_registration_number", ["university_registration_number"])
        batch_op.create_index("ix_users_admission_status", ["admission_status"])

    op.create_table(
        "student_admission_applications",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("submitted_full_name", sa.String(length=100), nullable=False),
        sa.Column("submitted_email", sa.String(length=255), nullable=False),
        sa.Column("university_registration_number", sa.String(length=64), nullable=False),
        sa.Column("submitted_college_code", sa.String(length=30), nullable=False),
        sa.Column("status", sa.String(length=30), server_default="PENDING_APPROVAL", nullable=False),
        sa.Column("assigned_college_id", sa.Integer(), sa.ForeignKey("colleges.id", ondelete="SET NULL"), nullable=True),
        sa.Column("reviewed_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("decision_reason", sa.Text(), nullable=True),
        sa.Column("validation_note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_student_admission_applications_user_id", "student_admission_applications", ["user_id"], unique=True)
    op.create_index("ix_student_admission_applications_submitted_email", "student_admission_applications", ["submitted_email"])
    op.create_index("ix_student_admission_applications_univ_reg", "student_admission_applications", ["university_registration_number"])
    op.create_index("ix_student_admission_applications_college_code", "student_admission_applications", ["submitted_college_code"])
    op.create_index("ix_student_admission_applications_status", "student_admission_applications", ["status"])
    op.create_index("ix_student_admission_applications_assigned_college", "student_admission_applications", ["assigned_college_id"])
    op.create_index("ix_student_admission_applications_reviewed_by", "student_admission_applications", ["reviewed_by_user_id"])

    op.create_table(
        "college_domain_access",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("college_id", sa.Integer(), sa.ForeignKey("colleges.id", ondelete="CASCADE"), nullable=False),
        sa.Column("domain_id", sa.Integer(), sa.ForeignKey("domains.id", ondelete="CASCADE"), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), server_default="1", nullable=False),
        sa.Column("updated_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("college_id", "domain_id", name="uq_college_domain_access"),
    )
    op.create_index("ix_college_domain_access_college_id", "college_domain_access", ["college_id"])
    op.create_index("ix_college_domain_access_domain_id", "college_domain_access", ["domain_id"])

    op.create_table(
        "college_learning_set_releases",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("college_id", sa.Integer(), sa.ForeignKey("colleges.id", ondelete="CASCADE"), nullable=False),
        sa.Column("domain_id", sa.Integer(), sa.ForeignKey("domains.id", ondelete="CASCADE"), nullable=False),
        sa.Column("set_number", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=20), server_default="locked", nullable=False),
        sa.Column("scheduled_release_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("released_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("released_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("college_id", "domain_id", "set_number", name="uq_college_domain_set_release"),
    )
    op.create_index("ix_college_learning_set_releases_college_id", "college_learning_set_releases", ["college_id"])
    op.create_index("ix_college_learning_set_releases_domain_id", "college_learning_set_releases", ["domain_id"])
    op.create_index("ix_college_learning_set_releases_status", "college_learning_set_releases", ["status"])


def downgrade() -> None:
    op.drop_table("college_learning_set_releases")
    op.drop_table("college_domain_access")
    op.drop_table("student_admission_applications")
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_index("ix_users_admission_status")
        batch_op.drop_index("ix_users_university_registration_number")
        batch_op.drop_column("admission_status")
        batch_op.drop_column("university_registration_number")
