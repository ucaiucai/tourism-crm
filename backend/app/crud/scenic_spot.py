from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.scenic_spot import ScenicSpot
from app.models.service_booking import ServiceBooking


def list_scenic_spots(db: Session) -> list[ScenicSpot]:
    stmt = select(ScenicSpot).order_by(ScenicSpot.id.desc())
    return list(db.scalars(stmt).all())


def get_scenic_spot(db: Session, scenic_spot_id: int) -> ScenicSpot | None:
    stmt = select(ScenicSpot).where(ScenicSpot.id == scenic_spot_id)
    return db.scalar(stmt)


def count_bookings_by_scenic_spot(db: Session, scenic_spot_id: int) -> int:
    stmt = select(func.count(ServiceBooking.id)).where(ServiceBooking.scenic_spot_id == scenic_spot_id)
    return int(db.scalar(stmt) or 0)
