"""add ticket_issued_count for partial ticketing

Revision ID: 20260306_0003
Revises: 20260306_0002
Create Date: 2026-03-06 17:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260306_0003"
down_revision: Union[str, Sequence[str], None] = "20260306_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "service_bookings",
        sa.Column("ticket_issued_count", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("service_bookings", "ticket_issued_count")
