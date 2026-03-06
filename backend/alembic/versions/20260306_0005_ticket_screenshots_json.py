"""ticket_screenshot -> ticket_screenshots JSON array

Revision ID: 20260306_0005
Revises: 20260306_0004
Create Date: 2026-03-06 19:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260306_0005"
down_revision: Union[str, Sequence[str], None] = "20260306_0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "booking_tourists",
        sa.Column("ticket_screenshots", sa.Text(), nullable=True),
    )
    conn = op.get_bind()
    conn.execute(
        sa.text(
            "UPDATE booking_tourists SET ticket_screenshots = CONCAT('[\"', REPLACE(COALESCE(ticket_screenshot,''), '\"', '\\\\\"'), '\"]') "
            "WHERE ticket_screenshot IS NOT NULL AND ticket_screenshot != ''"
        )
    )
    op.drop_column("booking_tourists", "ticket_screenshot")


def downgrade() -> None:
    op.add_column(
        "booking_tourists",
        sa.Column("ticket_screenshot", sa.String(length=500), nullable=True),
    )
    op.drop_column("booking_tourists", "ticket_screenshots")
