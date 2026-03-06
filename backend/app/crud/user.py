from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.role import Role
from app.models.service_booking import ServiceBooking
from app.models.user import User


def count_bookings_owned_by_user(db: Session, user_id: int) -> int:
    stmt = select(func.count(ServiceBooking.id)).where(ServiceBooking.owner_user_id == user_id)
    return int(db.scalar(stmt) or 0)


def get_user_by_id(db: Session, user_id: int) -> User | None:
    stmt = select(User).options(selectinload(User.roles)).where(User.id == user_id)
    return db.scalar(stmt)


def get_user_by_username(db: Session, username: str) -> User | None:
    stmt = select(User).options(selectinload(User.roles)).where(User.username == username)
    return db.scalar(stmt)


def list_users(db: Session) -> list[User]:
    stmt = select(User).options(selectinload(User.roles)).order_by(User.id.desc())
    return list(db.scalars(stmt).all())


def get_roles_by_codes(db: Session, role_codes: list[str]) -> list[Role]:
    if not role_codes:
        return []
    stmt = select(Role).where(Role.code.in_(role_codes))
    return list(db.scalars(stmt).all())
