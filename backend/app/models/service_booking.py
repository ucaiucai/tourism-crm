from datetime import date

from sqlalchemy import Date, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class ServiceBooking(Base, TimestampMixin):
    __tablename__ = "service_bookings"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_no: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    scenic_spot_id: Mapped[int] = mapped_column(ForeignKey("scenic_spots.id"), nullable=False)
    travel_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    ticket_status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False, index=True)  # 由游客出票状态聚合
    processing_status: Mapped[str] = mapped_column(String(20), default="new", nullable=False, index=True)
    owner_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    source_channel: Mapped[str] = mapped_column(String(50), default="manual", nullable=False)
    remark: Mapped[str] = mapped_column(Text, nullable=True)

    scenic_spot = relationship("ScenicSpot", back_populates="bookings")
    owner = relationship("User", back_populates="owned_bookings", foreign_keys=[owner_user_id])
    creator = relationship("User", foreign_keys=[created_by_user_id])
    tourists = relationship(
        "BookingTourist",
        back_populates="booking",
        cascade="all, delete-orphan",
    )
    logs = relationship(
        "BookingLog",
        back_populates="booking",
        cascade="all, delete-orphan",
        order_by="desc(BookingLog.created_at)",
    )
