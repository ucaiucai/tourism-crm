import json

from sqlalchemy.orm import Session

from app.models.booking_log import BookingLog
from app.models.service_booking import ServiceBooking
from app.models.user import User


def add_booking_log(
    db: Session,
    booking: ServiceBooking,
    operator: User,
    action: str,
    old_value: dict | None = None,
    new_value: dict | None = None,
    remark: str | None = None,
) -> BookingLog:
    log = BookingLog(
        booking_id=booking.id,
        action=action,
        old_value=json.dumps(old_value, ensure_ascii=False) if old_value else None,
        new_value=json.dumps(new_value, ensure_ascii=False) if new_value else None,
        operator_id=operator.id,
        remark=remark,
    )
    db.add(log)
    db.flush()
    return log
