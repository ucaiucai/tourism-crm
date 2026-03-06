"""move ticket to tourist level: remove ticket_issued_count, add tourist ticket_status/screenshot

Revision ID: 20260306_0004
Revises: 20260306_0003
Create Date: 2026-03-06 18:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260306_0004"
down_revision: Union[str, Sequence[str], None] = "20260306_0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_column("service_bookings", "ticket_issued_count")

    op.add_column(
        "booking_tourists",
        sa.Column("ticket_status", sa.String(length=20), nullable=False, server_default="pending"),
    )
    op.add_column(
        "booking_tourists",
        sa.Column("ticket_screenshot", sa.String(length=500), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("booking_tourists", "ticket_screenshot")
    op.drop_column("booking_tourists", "ticket_status")

    op.add_column(
        "service_bookings",
        sa.Column("ticket_issued_count", sa.Integer(), nullable=True),
    )
