from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class BookingLog(Base, TimestampMixin):
    __tablename__ = "booking_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("service_bookings.id", ondelete="CASCADE"), nullable=False)
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    old_value: Mapped[str] = mapped_column(Text, nullable=True)
    new_value: Mapped[str] = mapped_column(Text, nullable=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    remark: Mapped[str] = mapped_column(Text, nullable=True)

    booking = relationship("ServiceBooking", back_populates="logs")
    operator = relationship("User", back_populates="operated_logs")
