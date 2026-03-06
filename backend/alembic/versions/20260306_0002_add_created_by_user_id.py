"""add created_by_user_id to service_bookings

Revision ID: 20260306_0002
Revises: 20260306_0001
Create Date: 2026-03-06 16:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260306_0002"
down_revision: Union[str, Sequence[str], None] = "20260306_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "service_bookings",
        sa.Column("created_by_user_id", sa.Integer(), nullable=True),
    )
    op.create_foreign_key(
        "fk_service_bookings_created_by_user_id_users",
        "service_bookings",
        "users",
        ["created_by_user_id"],
        ["id"],
    )
    op.create_index(
        "ix_service_bookings_created_by_user_id",
        "service_bookings",
        ["created_by_user_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_service_bookings_created_by_user_id", table_name="service_bookings")
    op.drop_constraint(
        "fk_service_bookings_created_by_user_id_users",
        "service_bookings",
        type_="foreignkey",
    )
    op.drop_column("service_bookings", "created_by_user_id")
