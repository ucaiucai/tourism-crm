from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, require_roles
from app.core.exceptions import AppException
from app.models.user import User
from app.schemas.booking import (
    BookingCreate,
    BookingListItem,
    BookingRead,
    BookingStatusUpdate,
    BookingUpdate,
)
from app.schemas.common import PageResponse
from app.services.booking_service import (
    create_booking,
    get_booking_list,
    get_booking_or_404,
    serialize_booking,
    update_booking,
    update_booking_status,
)

router = APIRouter(prefix="/bookings", tags=["业务单管理"])


@router.get("", response_model=PageResponse[BookingListItem])
def get_bookings(
    scenic_spot_id: int | None = Query(default=None),
    owner_user_id: int | None = Query(default=None),
    travel_date: date | None = Query(default=None),
    ticket_status: str | None = Query(default=None),
    processing_status: str | None = Query(default=None),
    keyword: str | None = Query(default=None),
    current_user: User = Depends(require_roles("admin", "operator", "sales", "viewer")),
    db: Session = Depends(get_db_session),
) -> PageResponse[BookingListItem]:
    role_codes = {role.code for role in current_user.roles}
    resolved_owner_user_id = current_user.id if "sales" in role_codes and "admin" not in role_codes else owner_user_id
    bookings = get_booking_list(
        db=db,
        scenic_spot_id=scenic_spot_id,
        owner_user_id=resolved_owner_user_id,
        travel_date=travel_date,
        ticket_status=ticket_status,
        processing_status=processing_status,
        keyword=keyword,
    )
    items = [
        BookingListItem(
            id=booking.id,
            booking_no=booking.booking_no,
            scenic_spot_id=booking.scenic_spot_id,
            scenic_spot_name=booking.scenic_spot.name if booking.scenic_spot else "",
            travel_date=booking.travel_date,
            ticket_status=booking.ticket_status,
            processing_status=booking.processing_status,
            owner_user_id=booking.owner_user_id,
            owner_name=booking.owner.real_name if booking.owner else "",
            tourist_count=len(booking.tourists),
            created_at=booking.created_at,
        )
        for booking in bookings
    ]
    return PageResponse(total=len(items), items=items)


@router.post("", response_model=BookingRead)
def create_booking_endpoint(
    payload: BookingCreate,
    current_user: User = Depends(require_roles("admin", "operator", "sales")),
    db: Session = Depends(get_db_session),
) -> BookingRead:
    role_codes = {role.code for role in current_user.roles}
    if "sales" in role_codes and "admin" not in role_codes:
        payload = payload.model_copy(update={"owner_user_id": current_user.id})
    return serialize_booking(create_booking(db, payload, current_user))


@router.get("/{booking_id}", response_model=BookingRead)
def get_booking_detail(
    booking_id: int,
    current_user: User = Depends(require_roles("admin", "operator", "sales", "viewer")),
    db: Session = Depends(get_db_session),
) -> BookingRead:
    booking = get_booking_or_404(db, booking_id)
    role_codes = {role.code for role in current_user.roles}
    if "sales" in role_codes and "admin" not in role_codes and booking.owner_user_id != current_user.id:
        raise AppException("当前用户没有访问该业务单的权限", 403)
    return serialize_booking(booking)


@router.put("/{booking_id}", response_model=BookingRead)
def update_booking_endpoint(
    booking_id: int,
    payload: BookingUpdate,
    current_user: User = Depends(require_roles("admin", "operator")),
    db: Session = Depends(get_db_session),
) -> BookingRead:
    return serialize_booking(update_booking(db, booking_id, payload, current_user))


@router.patch("/{booking_id}/status", response_model=BookingRead)
def update_booking_status_endpoint(
    booking_id: int,
    payload: BookingStatusUpdate,
    current_user: User = Depends(require_roles("admin", "operator", "sales")),
    db: Session = Depends(get_db_session),
) -> BookingRead:
    booking = get_booking_or_404(db, booking_id)
    role_codes = {role.code for role in current_user.roles}
    if "sales" in role_codes and "admin" not in role_codes and booking.owner_user_id != current_user.id:
        raise AppException("当前用户没有更新该业务单的权限", 403)
    return serialize_booking(update_booking_status(db, booking_id, payload, current_user))
