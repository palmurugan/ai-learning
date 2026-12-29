"""create ticket_suggestions

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2026-12-19 10:05:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b2c3d4e5f6a7"
down_revision: str | Sequence[str] | None = "a1b2c3d4e5f6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ticket_suggestions",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("ticket_id", sa.UUID(), nullable=False),
        sa.Column("suggested_resolution", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Text(), nullable=True),
        sa.Column("source_ticket_ids", postgresql.ARRAY(sa.UUID()), nullable=False),
        sa.Column("top_similarity", sa.REAL(), nullable=False),
        sa.Column("retrieval_config", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "feedback",
            sa.Enum(
                "pending",
                "accepted",
                "edited",
                "rejected",
                name="suggestion_feedback",
                schema="ai_learning",
            ),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("feedback_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["ticket_id"], ["ai_learning.tickets.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        schema="ai_learning",
    )
    op.create_index(
        "ix_ticket_suggestions_ticket_id", "ticket_suggestions", ["ticket_id"], schema="ai_learning"
    )
    op.create_index(
        "ix_ticket_suggestions_feedback", "ticket_suggestions", ["feedback"], schema="ai_learning"
    )


def downgrade() -> None:
    op.drop_table("ticket_suggestions", schema="ai_learning")
    op.execute("DROP TYPE IF EXISTS ai_learning.suggestion_feedback")
