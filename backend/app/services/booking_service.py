from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.crud.booking import get_booking, list_bookings
from app.crud.scenic_spot import get_scenic_spot
from app.crud.user import get_user_by_id
from app.models.booking_tourist import BookingTourist
from app.models.service_booking import ServiceBooking
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingStatusUpdate, BookingUpdate, TouristTicketUpdate
from app.services.booking_log_service import add_booking_log
from app.models.booking_tourist import _parse_screenshots, _serialize_screenshots
from app.utils.serial_no import generate_booking_no


def _ticket_status_from_tourists(tourists: list) -> tuple[str, int]:
    """根据游客出票状态计算业务单出票状态和已出票数量"""
    if not tourists:
        return "pending", 0
    issued = sum(1 for t in tourists if getattr(t, "ticket_status", "pending") == "issued")
    total = len(tourists)
    if issued == 0:
        return "pending", 0
    if issued == total:
        return "issued", issued
    return "partial", issued


def _sync_booking_ticket_status(booking: ServiceBooking) -> None:
    """根据游客出票状态同步业务单 ticket_status（用于列表筛选）"""
    booking.ticket_status, _ = _ticket_status_from_tourists(booking.tourists)


def serialize_booking(booking: ServiceBooking):
    ts, issued_count = _ticket_status_from_tourists(booking.tourists)
    return {
        "id": booking.id,
        "booking_no": booking.booking_no,
        "scenic_spot_id": booking.scenic_spot_id,
        "scenic_spot_name": booking.scenic_spot.name if booking.scenic_spot else "",
        "travel_date": booking.travel_date,
        "ticket_status": ts,
        "processing_status": booking.processing_status,
        "owner_user_id": booking.owner_user_id,
        "owner_name": booking.owner.real_name if booking.owner else "",
        "created_by_name": booking.creator.real_name if booking.creator else None,
        "source_channel": booking.source_channel,
        "remark": booking.remark,
        "tourists": [
            {
                "id": t.id,
                "booking_id": t.booking_id,
                "name": t.name,
                "id_card_no": t.id_card_no,
                "mobile": t.mobile,
                "vehicle_no": t.vehicle_no,
                "ticket_status": t.ticket_status,
                "ticket_screenshots": _parse_screenshots(t.ticket_screenshots),
                "created_at": t.created_at,
                "updated_at": t.updated_at,
            }
            for t in booking.tourists
        ],
        "logs": [
            {
                "id": log.id,
                "booking_id": log.booking_id,
                "action": log.action,
                "old_value": log.old_value,
                "new_value": log.new_value,
                "operator_id": log.operator_id,
                "operator_name": log.operator.real_name if log.operator else None,
                "remark": log.remark,
                "created_at": log.created_at,
                "updated_at": log.updated_at,
            }
            for log in booking.logs
        ],
        "created_at": booking.created_at,
        "updated_at": booking.updated_at,
    }


def create_booking(db: Session, payload: BookingCreate, operator: User) -> ServiceBooking:
    scenic_spot = get_scenic_spot(db, payload.scenic_spot_id)
    owner_id = payload.owner_user_id or operator.id
    owner = get_user_by_id(db, owner_id)
    if not scenic_spot:
        raise AppException("景点不存在")
    if not owner:
        raise AppException("负责人不存在")

    booking = ServiceBooking(
        booking_no=generate_booking_no(),
        scenic_spot_id=payload.scenic_spot_id,
        travel_date=payload.travel_date,
        ticket_status="pending",
        processing_status=payload.processing_status,
        owner_user_id=owner_id,
        created_by_user_id=operator.id,
        source_channel=payload.source_channel,
        remark=payload.remark,
    )
    def _screenshots(t):
        urls = getattr(t, "ticket_screenshots", None) or getattr(t, "ticket_screenshot", None)
        if isinstance(urls, list):
            return _serialize_screenshots(urls)
        if isinstance(urls, str) and urls:
            return _serialize_screenshots([urls])
        return None

    booking.tourists = [
        BookingTourist(
            name=t.name,
            id_card_no=t.id_card_no,
            mobile=t.mobile,
            vehicle_no=t.vehicle_no,
            ticket_status=getattr(t, "ticket_status", "pending") or "pending",
            ticket_screenshots=_screenshots(t),
        )
        for t in payload.tourists
    ]
    db.add(booking)
    db.flush()
    _sync_booking_ticket_status(booking)

    add_booking_log(
        db=db,
        booking=booking,
        operator=operator,
        action="create_booking",
        new_value={"booking_no": booking.booking_no},
        remark="创建业务单",
    )
    db.commit()
    db.refresh(booking)
    return get_booking(db, booking.id) or booking


def update_booking(db: Session, booking_id: int, payload: BookingUpdate, operator: User) -> ServiceBooking:
    booking = get_booking(db, booking_id)
    if not booking:
        raise AppException("业务单不存在", 404)

    original = {
        "scenic_spot_id": booking.scenic_spot_id,
        "travel_date": booking.travel_date.isoformat(),
        "ticket_status": booking.ticket_status,
        "processing_status": booking.processing_status,
        "owner_user_id": booking.owner_user_id,
    }

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(booking, field, value)
    _sync_booking_ticket_status(booking)

    add_booking_log(
        db=db,
        booking=booking,
        operator=operator,
        action="update_booking",
        old_value=original,
        new_value=payload.model_dump(exclude_none=True),
        remark="更新业务单",
    )
    db.commit()
    db.refresh(booking)
    return get_booking(db, booking.id) or booking


def update_booking_status(
    db: Session,
    booking_id: int,
    payload: BookingStatusUpdate,
    operator: User,
) -> ServiceBooking:
    booking = get_booking(db, booking_id)
    if not booking:
        raise AppException("业务单不存在", 404)

    old_value = {
        "ticket_status": booking.ticket_status,
        "processing_status": booking.processing_status,
    }

    if payload.ticket_status:
        for t in booking.tourists:
            t.ticket_status = payload.ticket_status
        _sync_booking_ticket_status(booking)
    if payload.processing_status:
        booking.processing_status = payload.processing_status

    add_booking_log(
        db=db,
        booking=booking,
        operator=operator,
        action="update_status",
        old_value=old_value,
        new_value={
            "ticket_status": booking.ticket_status,
            "processing_status": booking.processing_status,
        },
        remark=payload.remark or "更新状态",
    )
    db.commit()
    db.refresh(booking)
    return get_booking(db, booking.id) or booking


def update_tourist_ticket(
    db: Session,
    booking_id: int,
    tourist_id: int,
    payload: TouristTicketUpdate,
    operator: User,
) -> ServiceBooking:
    booking = get_booking(db, booking_id)
    if not booking:
        raise AppException("业务单不存在", 404)
    tourist = next((t for t in booking.tourists if t.id == tourist_id), None)
    if not tourist:
        raise AppException("游客不存在", 404)
    if payload.ticket_status not in ("pending", "issued"):
        raise AppException("出票状态须为 pending 或 issued")
    tourist.ticket_status = payload.ticket_status
    if payload.ticket_screenshots is not None:
        tourist.ticket_screenshots = _serialize_screenshots(payload.ticket_screenshots)
    _sync_booking_ticket_status(booking)
    add_booking_log(
        db=db,
        booking=booking,
        operator=operator,
        action="update_tourist_ticket",
        new_value={"tourist_id": tourist_id, "ticket_status": payload.ticket_status},
        remark="更新游客出票状态",
    )
    db.commit()
    db.refresh(booking)
    return get_booking(db, booking.id) or booking


def get_booking_or_404(db: Session, booking_id: int) -> ServiceBooking:
    booking = get_booking(db, booking_id)
    if not booking:
        raise AppException("业务单不存在", 404)
    return booking


def delete_booking(db: Session, booking_id: int) -> None:
    booking = get_booking(db, booking_id)
    if not booking:
        raise AppException("业务单不存在", 404)
    db.delete(booking)
    db.commit()


def get_booking_list(
    db: Session,
    scenic_spot_id: int | None,
    owner_user_id: int | None,
    created_by_user_id: int | None,
    travel_date,
    ticket_status: str | None,
    processing_status: str | None,
    keyword: str | None,
) -> list[ServiceBooking]:
    return list_bookings(
        db=db,
        scenic_spot_id=scenic_spot_id,
        owner_user_id=owner_user_id,
        created_by_user_id=created_by_user_id,
        travel_date=travel_date,
        ticket_status=ticket_status,
        processing_status=processing_status,
        keyword=keyword,
    )
