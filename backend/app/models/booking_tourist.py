from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class BookingTourist(Base, TimestampMixin):
    __tablename__ = "booking_tourists"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("service_bookings.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    id_card_no: Mapped[str] = mapped_column(String(18), nullable=False, index=True)
    mobile: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    vehicle_no: Mapped[str] = mapped_column(String(20), nullable=True)

    booking = relationship("ServiceBooking", back_populates="tourists")
