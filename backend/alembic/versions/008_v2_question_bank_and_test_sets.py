"""OpportunityAI v2 Question Bank, Test Sets, and Diagnostic Tests

Revision ID: 008_v2_questions
Revises: 007_v2_onboarding
Create Date: 2026-10-30 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "008_v2_questions"
down_revision: Union[str, None] = "007_v2_onboarding"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create questions table
    op.create_table(
        "questions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("domain_id", sa.Integer(), nullable=False),
        sa.Column("skill_id", sa.Integer(), nullable=False),
        sa.Column("pattern", sa.String(length=30), nullable=False),
        sa.Column("difficulty", sa.String(length=20), nullable=False),
        sa.Column("question_text", sa.Text(), nullable=False),
        sa.Column("options", sa.JSON(), nullable=False),
        sa.Column("correct_answer", sa.String(length=255), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=20), server_default="draft", nullable=False),
        sa.Column("reviewer_note", sa.String(length=255), server_default="NEEDS HUMAN REVIEW", nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["domain_id"], ["domains.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_questions_id"), "questions", ["id"], unique=False)
    op.create_index(op.f("ix_questions_domain_id"), "questions", ["domain_id"], unique=False)
    op.create_index(op.f("ix_questions_skill_id"), "questions", ["skill_id"], unique=False)
    op.create_index(op.f("ix_questions_status"), "questions", ["status"], unique=False)

    # 2. Create test_sets table
    op.create_table(
        "test_sets",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("domain_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("version", sa.Integer(), server_default="1", nullable=False),
        sa.Column("status", sa.String(length=20), server_default="draft", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["domain_id"], ["domains.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_test_sets_id"), "test_sets", ["id"], unique=False)
    op.create_index(op.f("ix_test_sets_domain_id"), "test_sets", ["domain_id"], unique=False)
    op.create_index(op.f("ix_test_sets_status"), "test_sets", ["status"], unique=False)

    # 3. Create test_set_questions table
    op.create_table(
        "test_set_questions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("test_set_id", sa.Integer(), nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["test_set_id"], ["test_sets.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["question_id"], ["questions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("test_set_id", "position", name="uq_test_set_position"),
        sa.UniqueConstraint("test_set_id", "question_id", name="uq_test_set_question"),
    )
    op.create_index(op.f("ix_test_set_questions_id"), "test_set_questions", ["id"], unique=False)
    op.create_index(op.f("ix_test_set_questions_test_set_id"), "test_set_questions", ["test_set_id"], unique=False)
    op.create_index(op.f("ix_test_set_questions_question_id"), "test_set_questions", ["question_id"], unique=False)

    # 4. Create diagnostic_tests table
    op.create_table(
        "diagnostic_tests",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("domain_id", sa.Integer(), nullable=False),
        sa.Column("test_set_id", sa.Integer(), nullable=False),
        sa.Column("random_seed", sa.Integer(), nullable=False),
        sa.Column("total_questions", sa.Integer(), server_default="30", nullable=False),
        sa.Column("time_limit_minutes", sa.Integer(), server_default="30", nullable=False),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_completed", sa.Boolean(), server_default=sa.text("0"), nullable=False),
        sa.Column("score", sa.Integer(), server_default="0", nullable=False),
        sa.Column("percentage", sa.Float(), server_default="0.0", nullable=False),
        sa.Column("starting_level", sa.String(length=30), nullable=True),
        sa.Column("score_basic", sa.Integer(), server_default="0", nullable=False),
        sa.Column("score_intermediate", sa.Integer(), server_default="0", nullable=False),
        sa.Column("score_advanced", sa.Integer(), server_default="0", nullable=False),
        sa.Column("tab_switch_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("skill_scores", sa.JSON(), server_default=sa.text("'{}'"), nullable=False),
        sa.Column("question_order", sa.JSON(), server_default=sa.text("'[]'"), nullable=False),
        sa.Column("shuffled_data", sa.JSON(), server_default=sa.text("'{}'"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["domain_id"], ["domains.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["test_set_id"], ["test_sets.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_diagnostic_tests_id"), "diagnostic_tests", ["id"], unique=False)
    op.create_index(op.f("ix_diagnostic_tests_user_id"), "diagnostic_tests", ["user_id"], unique=False)
    op.create_index(op.f("ix_diagnostic_tests_domain_id"), "diagnostic_tests", ["domain_id"], unique=False)

    # 5. Create test_answers table
    op.create_table(
        "test_answers",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("test_id", sa.Integer(), nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("selected_answer", sa.String(length=255), nullable=True),
        sa.Column("is_correct", sa.Boolean(), server_default=sa.text("0"), nullable=False),
        sa.Column("time_spent_seconds", sa.Integer(), server_default="0", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["test_id"], ["diagnostic_tests.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["question_id"], ["questions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_test_answers_id"), "test_answers", ["id"], unique=False)
    op.create_index(op.f("ix_test_answers_test_id"), "test_answers", ["test_id"], unique=False)
    op.create_index(op.f("ix_test_answers_question_id"), "test_answers", ["question_id"], unique=False)


def downgrade() -> None:
    op.drop_table("test_answers")
    op.drop_table("diagnostic_tests")
    op.drop_table("test_set_questions")
    op.drop_table("test_sets")
    op.drop_table("questions")
