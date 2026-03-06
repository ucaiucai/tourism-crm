"""init schema

Revision ID: 20260306_0001
Revises:
Create Date: 2026-03-06 14:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260306_0001"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "roles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_roles"),
        sa.UniqueConstraint("code", name="uq_roles_code"),
    )
    op.create_index("ix_roles_code", "roles", ["code"], unique=False)
    op.create_index("ix_roles_id", "roles", ["id"], unique=False)

    op.create_table(
        "scenic_spots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("city", sa.String(length=50), nullable=True),
        sa.Column("address", sa.String(length=255), nullable=True),
        sa.Column("contact_person", sa.String(length=50), nullable=True),
        sa.Column("contact_phone", sa.String(length=20), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="enabled"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_scenic_spots"),
        sa.UniqueConstraint("name", name="uq_scenic_spots_name"),
    )
    op.create_index("ix_scenic_spots_id", "scenic_spots", ["id"], unique=False)
    op.create_index("ix_scenic_spots_name", "scenic_spots", ["name"], unique=False)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(length=50), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("real_name", sa.String(length=50), nullable=False),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="enabled"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
        sa.UniqueConstraint("username", name="uq_users_username"),
    )
    op.create_index("ix_users_id", "users", ["id"], unique=False)
    op.create_index("ix_users_phone", "users", ["phone"], unique=False)
    op.create_index("ix_users_username", "users", ["username"], unique=False)

    op.create_table(
        "user_roles",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["role_id"], ["roles.id"], name="fk_user_roles_role_id_roles", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_user_roles_user_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "role_id", name="pk_user_roles"),
    )

    op.create_table(
        "service_bookings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("booking_no", sa.String(length=32), nullable=False),
        sa.Column("scenic_spot_id", sa.Integer(), nullable=False),
        sa.Column("travel_date", sa.Date(), nullable=False),
        sa.Column("ticket_status", sa.String(length=20), nullable=False, server_default="pending"),
        sa.Column("processing_status", sa.String(length=20), nullable=False, server_default="new"),
        sa.Column("owner_user_id", sa.Integer(), nullable=False),
        sa.Column("source_channel", sa.String(length=50), nullable=False, server_default="manual"),
        sa.Column("remark", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(
            ["owner_user_id"], ["users.id"], name="fk_service_bookings_owner_user_id_users"
        ),
        sa.ForeignKeyConstraint(
            ["scenic_spot_id"], ["scenic_spots.id"], name="fk_service_bookings_scenic_spot_id_scenic_spots"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_service_bookings"),
        sa.UniqueConstraint("booking_no", name="uq_service_bookings_booking_no"),
    )
    op.create_index("ix_service_bookings_booking_no", "service_bookings", ["booking_no"], unique=False)
    op.create_index("ix_service_bookings_id", "service_bookings", ["id"], unique=False)
    op.create_index("ix_service_bookings_owner_user_id", "service_bookings", ["owner_user_id"], unique=False)
    op.create_index("ix_service_bookings_processing_status", "service_bookings", ["processing_status"], unique=False)
    op.create_index("ix_service_bookings_ticket_status", "service_bookings", ["ticket_status"], unique=False)
    op.create_index("ix_service_bookings_travel_date", "service_bookings", ["travel_date"], unique=False)

    op.create_table(
        "booking_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("booking_id", sa.Integer(), nullable=False),
        sa.Column("action", sa.String(length=50), nullable=False),
        sa.Column("old_value", sa.Text(), nullable=True),
        sa.Column("new_value", sa.Text(), nullable=True),
        sa.Column("operator_id", sa.Integer(), nullable=False),
        sa.Column("remark", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(
            ["booking_id"], ["service_bookings.id"], name="fk_booking_logs_booking_id_service_bookings", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["operator_id"], ["users.id"], name="fk_booking_logs_operator_id_users"),
        sa.PrimaryKeyConstraint("id", name="pk_booking_logs"),
    )
    op.create_index("ix_booking_logs_id", "booking_logs", ["id"], unique=False)

    op.create_table(
        "booking_tourists",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("booking_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("id_card_no", sa.String(length=18), nullable=False),
        sa.Column("mobile", sa.String(length=20), nullable=False),
        sa.Column("vehicle_no", sa.String(length=20), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(
            ["booking_id"],
            ["service_bookings.id"],
            name="fk_booking_tourists_booking_id_service_bookings",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_booking_tourists"),
    )
    op.create_index("ix_booking_tourists_booking_id", "booking_tourists", ["booking_id"], unique=False)
    op.create_index("ix_booking_tourists_id", "booking_tourists", ["id"], unique=False)
    op.create_index("ix_booking_tourists_id_card_no", "booking_tourists", ["id_card_no"], unique=False)
    op.create_index("ix_booking_tourists_mobile", "booking_tourists", ["mobile"], unique=False)
    op.create_index("ix_booking_tourists_name", "booking_tourists", ["name"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_booking_tourists_name", table_name="booking_tourists")
    op.drop_index("ix_booking_tourists_mobile", table_name="booking_tourists")
    op.drop_index("ix_booking_tourists_id_card_no", table_name="booking_tourists")
    op.drop_index("ix_booking_tourists_id", table_name="booking_tourists")
    op.drop_index("ix_booking_tourists_booking_id", table_name="booking_tourists")
    op.drop_table("booking_tourists")

    op.drop_index("ix_booking_logs_id", table_name="booking_logs")
    op.drop_table("booking_logs")

    op.drop_index("ix_service_bookings_travel_date", table_name="service_bookings")
    op.drop_index("ix_service_bookings_ticket_status", table_name="service_bookings")
    op.drop_index("ix_service_bookings_processing_status", table_name="service_bookings")
    op.drop_index("ix_service_bookings_owner_user_id", table_name="service_bookings")
    op.drop_index("ix_service_bookings_id", table_name="service_bookings")
    op.drop_index("ix_service_bookings_booking_no", table_name="service_bookings")
    op.drop_table("service_bookings")

    op.drop_table("user_roles")

    op.drop_index("ix_users_username", table_name="users")
    op.drop_index("ix_users_phone", table_name="users")
    op.drop_index("ix_users_id", table_name="users")
    op.drop_table("users")

    op.drop_index("ix_scenic_spots_name", table_name="scenic_spots")
    op.drop_index("ix_scenic_spots_id", table_name="scenic_spots")
    op.drop_table("scenic_spots")

    op.drop_index("ix_roles_id", table_name="roles")
    op.drop_index("ix_roles_code", table_name="roles")
    op.drop_table("roles")
