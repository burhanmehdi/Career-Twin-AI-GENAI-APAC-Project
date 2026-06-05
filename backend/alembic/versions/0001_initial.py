"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-06-05
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table("users", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("email", sa.String(255), nullable=False), sa.Column("full_name", sa.String(255), nullable=False), sa.Column("hashed_password", sa.String(255), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    for table, payload_col in [
        ("resumes", "extracted"),
        ("career_profiles", "profile"),
        ("roadmaps", "plan"),
        ("skill_gaps", "gap"),
        ("resume_reviews", "review"),
        ("activity_logs", "details"),
    ]:
        cols = [sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now())]
        if table == "resumes":
            cols += [sa.Column("filename", sa.String(255), nullable=False), sa.Column("content_text", sa.Text(), nullable=False)]
        if table == "career_profiles":
            cols += [sa.Column("resume_id", sa.Integer(), sa.ForeignKey("resumes.id"), nullable=True)]
        if table in {"roadmaps", "skill_gaps"}:
            cols += [sa.Column("target_role", sa.String(120), nullable=False)]
        if table == "activity_logs":
            cols += [sa.Column("action", sa.String(120), nullable=False)]
        cols += [sa.Column(payload_col, sa.JSON(), nullable=False)]
        op.create_table(table, *cols)
        op.create_index(f"ix_{table}_user_id", table, ["user_id"])
    op.create_table("career_scores", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False), sa.Column("technical_score", sa.Integer(), nullable=False), sa.Column("project_score", sa.Integer(), nullable=False), sa.Column("experience_score", sa.Integer(), nullable=False), sa.Column("communication_score", sa.Integer(), nullable=False), sa.Column("overall_score", sa.Integer(), nullable=False), sa.Column("role_matches", sa.JSON(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_career_scores_user_id", "career_scores", ["user_id"])


def downgrade() -> None:
    for table in ["career_scores", "activity_logs", "resume_reviews", "skill_gaps", "roadmaps", "career_profiles", "resumes", "users"]:
        op.drop_table(table)
