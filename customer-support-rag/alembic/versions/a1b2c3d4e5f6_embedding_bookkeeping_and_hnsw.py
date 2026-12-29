"""embedding bookkeeping and hnsw index

Revision ID: a1b2c3d4e5f6
Revises: c246a4e6665f
Create Date: 2026-12-19 10:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a1b2c3d4e5f6"
down_revision: str | Sequence[str] | None = "c246a4e6665f"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "tickets", sa.Column("embedding_model", sa.String(length=100), nullable=True),
        schema="ai_learning",
    )
    op.add_column(
        "tickets", sa.Column("embedding_text_hash", sa.CHAR(length=64), nullable=True),
        schema="ai_learning",
    )
    op.add_column(
        "tickets", sa.Column("embedded_at", sa.DateTime(timezone=True), nullable=True),
        schema="ai_learning",
    )
    # Partial index: only searchable rows. Queries must repeat the same WHERE clause.
    op.execute(
        """
        CREATE INDEX ix_tickets_embedding_hnsw
        ON ai_learning.tickets USING hnsw (embedding vector_cosine_ops)
        WITH (m = 16, ef_construction = 64)
        WHERE status = 'resolved' AND embedding IS NOT NULL
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ai_learning.ix_tickets_embedding_hnsw")
    op.drop_column("tickets", "embedded_at", schema="ai_learning")
    op.drop_column("tickets", "embedding_text_hash", schema="ai_learning")
    op.drop_column("tickets", "embedding_model", schema="ai_learning")
