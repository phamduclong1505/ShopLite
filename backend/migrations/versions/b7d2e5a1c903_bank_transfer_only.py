"""bank transfer only: convert old cod/vnpay orders

Revision ID: b7d2e5a1c903
Revises: 44b9f65c39da
Create Date: 2026-12-09 00:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'b7d2e5a1c903'
down_revision: Union[str, None] = '44b9f65c39da'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("UPDATE orders SET payment_method = 'bank_transfer' WHERE payment_method <> 'bank_transfer'")
    with op.batch_alter_table('orders', schema=None) as batch_op:
        batch_op.alter_column('payment_method', existing_type=sa.String(length=20),
                              server_default='bank_transfer', existing_nullable=False)


def downgrade() -> None:
    # Original methods of converted orders cannot be restored.
    with op.batch_alter_table('orders', schema=None) as batch_op:
        batch_op.alter_column('payment_method', existing_type=sa.String(length=20),
                              server_default='cod', existing_nullable=False)
