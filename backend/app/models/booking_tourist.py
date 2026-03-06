import json

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


def _parse_screenshots(raw: str | None) -> list[str]:
    if not raw:
        return []
    try:
        out = json.loads(raw)
        return out if isinstance(out, list) else []
    except (json.JSONDecodeError, TypeError):
        return []


def _serialize_screenshots(urls: list[str] | None) -> str | None:
    if not urls:
        return None
    return json.dumps(urls, ensure_ascii=False)


class BookingTourist(Base, TimestampMixin):
    __tablename__ = "booking_tourists"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("service_bookings.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    id_card_no: Mapped[str] = mapped_column(String(18), nullable=False, index=True)
    mobile: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    vehicle_no: Mapped[str] = mapped_column(String(20), nullable=True)
    ticket_status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)  # pending | issued
    ticket_screenshots: Mapped[str | None] = mapped_column(Text, nullable=True)  # 出票截图 URL 列表 JSON

    booking = relationship("ServiceBooking", back_populates="tourists")

    @property
    def ticket_screenshots_list(self) -> list[str]:
        return _parse_screenshots(self.ticket_screenshots)
