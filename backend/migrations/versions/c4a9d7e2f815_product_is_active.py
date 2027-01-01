"""product is_active (soft delete)

Revision ID: c4a9d7e2f815
Revises: b7d2e5a1c903
"""
from alembic import op
import sqlalchemy as sa

revision = "c4a9d7e2f815"
down_revision = "b7d2e5a1c903"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("products") as batch:
        batch.add_column(sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()))


def downgrade() -> None:
    with op.batch_alter_table("products") as batch:
        batch.drop_column("is_active")
