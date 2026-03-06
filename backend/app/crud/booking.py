from datetime import date

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.booking_tourist import BookingTourist
from app.models.booking_log import BookingLog
from app.models.service_booking import ServiceBooking


def get_booking(db: Session, booking_id: int) -> ServiceBooking | None:
    stmt = (
        select(ServiceBooking)
        .options(
            joinedload(ServiceBooking.scenic_spot),
            joinedload(ServiceBooking.owner),
            joinedload(ServiceBooking.creator),
            selectinload(ServiceBooking.tourists),
            selectinload(ServiceBooking.logs).joinedload(BookingLog.operator),
        )
        .where(ServiceBooking.id == booking_id)
    )
    return db.scalar(stmt)


def list_bookings(
    db: Session,
    scenic_spot_id: int | None = None,
    owner_user_id: int | None = None,
    created_by_user_id: int | None = None,
    travel_date: date | None = None,
    ticket_status: str | None = None,
    processing_status: str | None = None,
    keyword: str | None = None,
) -> list[ServiceBooking]:
    stmt = (
        select(ServiceBooking)
        .options(
            joinedload(ServiceBooking.scenic_spot),
            joinedload(ServiceBooking.owner),
            joinedload(ServiceBooking.creator),
            selectinload(ServiceBooking.tourists),
        )
        .order_by(ServiceBooking.travel_date.desc(), ServiceBooking.id.desc())
    )

    if scenic_spot_id:
        stmt = stmt.where(ServiceBooking.scenic_spot_id == scenic_spot_id)
    if owner_user_id:
        stmt = stmt.where(ServiceBooking.owner_user_id == owner_user_id)
    if created_by_user_id:
        stmt = stmt.where(ServiceBooking.created_by_user_id == created_by_user_id)
    if travel_date:
        stmt = stmt.where(ServiceBooking.travel_date == travel_date)
    if ticket_status:
        stmt = stmt.where(ServiceBooking.ticket_status == ticket_status)
    if processing_status:
        stmt = stmt.where(ServiceBooking.processing_status == processing_status)
    if keyword:
        stmt = stmt.join(ServiceBooking.tourists).where(
            or_(
                BookingTourist.name.like(f"%{keyword}%"),
                BookingTourist.mobile.like(f"%{keyword}%"),
                BookingTourist.id_card_no.like(f"%{keyword}%"),
                ServiceBooking.booking_no.like(f"%{keyword}%"),
            )
        )

    return list(db.scalars(stmt).unique().all())


def count_booking_tourists(db: Session, booking_id: int) -> int:
    stmt = select(func.count(BookingTourist.id)).where(BookingTourist.booking_id == booking_id)
    return int(db.scalar(stmt) or 0)
