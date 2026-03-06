from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.scenic_spot import ScenicSpot


def list_scenic_spots(db: Session) -> list[ScenicSpot]:
    stmt = select(ScenicSpot).order_by(ScenicSpot.id.desc())
    return list(db.scalars(stmt).all())


def get_scenic_spot(db: Session, scenic_spot_id: int) -> ScenicSpot | None:
    stmt = select(ScenicSpot).where(ScenicSpot.id == scenic_spot_id)
    return db.scalar(stmt)
