"""Multi-Agent System tables and local FTS5 RAG index

Revision ID: 026_agent_system
Revises: 025_auth_token_revocation
Create Date: 2026-12-10 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "026_agent_system"
down_revision: Union[str, None] = "025_auth_token_revocation"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "agent_conversations",
        sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("college_id", sa.Integer(), sa.ForeignKey("colleges.id", ondelete="SET NULL"), nullable=True),
        sa.Column("role_snapshot", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=160), server_default="New Assistant Thread", nullable=False),
        sa.Column("active_agent", sa.String(length=32), server_default="auto", nullable=False),
        sa.Column("is_archived", sa.Boolean(), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_agent_conversations_user_id", "agent_conversations", ["user_id"])
    op.create_index("ix_agent_conversations_college_id", "agent_conversations", ["college_id"])

    op.create_table(
        "agent_messages",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column("conversation_id", sa.String(length=36), sa.ForeignKey("agent_conversations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("sender", sa.String(length=16), nullable=False),
        sa.Column("agent_used", sa.String(length=32), nullable=True),
        sa.Column("intent", sa.String(length=64), nullable=True),
        sa.Column("mode", sa.String(length=24), server_default="explain", nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("sources_json", sa.JSON(), nullable=False),
        sa.Column("plan_steps_json", sa.JSON(), nullable=False),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_agent_messages_conversation_id", "agent_messages", ["conversation_id"])

    op.create_table(
        "agent_tool_executions",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column("conversation_id", sa.String(length=36), sa.ForeignKey("agent_conversations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("message_id", sa.Integer(), sa.ForeignKey("agent_messages.id", ondelete="SET NULL"), nullable=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("college_id", sa.Integer(), nullable=True),
        sa.Column("agent_name", sa.String(length=32), nullable=False),
        sa.Column("tool_name", sa.String(length=64), nullable=False),
        sa.Column("read_or_write", sa.String(length=8), nullable=False),
        sa.Column("arguments_json", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("idempotency_key", sa.String(length=96), nullable=True),
        sa.Column("result_summary_json", sa.JSON(), nullable=False),
        sa.Column("error_message", sa.String(length=300), nullable=True),
        sa.Column("duration_ms", sa.Integer(), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_agent_tool_executions_conversation_id", "agent_tool_executions", ["conversation_id"])
    op.create_index("ix_agent_tool_executions_user_id", "agent_tool_executions", ["user_id"])
    op.create_index("ix_agent_tool_executions_tool_name", "agent_tool_executions", ["tool_name"])
    op.create_index("ix_agent_tool_executions_status", "agent_tool_executions", ["status"])

    op.create_table(
        "agent_approval_requests",
        sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
        sa.Column("conversation_id", sa.String(length=36), sa.ForeignKey("agent_conversations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("college_id", sa.Integer(), nullable=True),
        sa.Column("agent_name", sa.String(length=32), nullable=False),
        sa.Column("tool_name", sa.String(length=64), nullable=False),
        sa.Column("arguments_json", sa.JSON(), nullable=False),
        sa.Column("impact_summary", sa.String(length=400), nullable=False),
        sa.Column("idempotency_key", sa.String(length=96), nullable=False),
        sa.Column("status", sa.String(length=24), server_default="pending", nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("execution_result_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_agent_approval_requests_conversation_id", "agent_approval_requests", ["conversation_id"])
    op.create_index("ix_agent_approval_requests_user_id", "agent_approval_requests", ["user_id"])
    op.create_index("ix_agent_approval_requests_idempotency_key", "agent_approval_requests", ["idempotency_key"], unique=True)
    op.create_index("ix_agent_approval_requests_status", "agent_approval_requests", ["status"])

    op.create_table(
        "agent_knowledge_chunks",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column("doc_key", sa.String(length=160), nullable=False),
        sa.Column("source_path", sa.String(length=240), nullable=False),
        sa.Column("section_title", sa.String(length=200), nullable=False),
        sa.Column("category", sa.String(length=48), server_default="platform", nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("content_hash", sa.String(length=64), nullable=False),
        sa.Column("version_tag", sa.String(length=48), server_default="v1", nullable=False),
        sa.Column("visibility_roles_json", sa.JSON(), nullable=False),
        sa.Column("sensitivity", sa.String(length=32), server_default="public_platform", nullable=False),
        sa.Column("embedding_json", sa.JSON(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_agent_knowledge_chunks_doc_key", "agent_knowledge_chunks", ["doc_key"], unique=True)
    op.create_index("ix_agent_knowledge_chunks_category", "agent_knowledge_chunks", ["category"])
    op.create_index("ix_agent_knowledge_chunks_content_hash", "agent_knowledge_chunks", ["content_hash"])

    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        op.execute(
            sa.text(
                "CREATE VIRTUAL TABLE IF NOT EXISTS agent_knowledge_fts "
                "USING fts5(doc_key UNINDEXED, section_title, content, category UNINDEXED)"
            )
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        op.execute(sa.text("DROP TABLE IF EXISTS agent_knowledge_fts"))
    op.drop_table("agent_knowledge_chunks")
    op.drop_table("agent_approval_requests")
    op.drop_table("agent_tool_executions")
    op.drop_table("agent_messages")
    op.drop_table("agent_conversations")
