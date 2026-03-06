from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, require_roles
from app.models.booking_log import BookingLog
from app.models.booking_tourist import BookingTourist
from app.models.scenic_spot import ScenicSpot
from app.models.service_booking import ServiceBooking
from app.models.user import User

router = APIRouter(prefix="/dashboard", tags=["运营看板"])


@router.get("")
def get_dashboard(
    current_user: User = Depends(require_roles("admin", "operator", "sales", "viewer")),
    db: Session = Depends(get_db_session),
) -> dict:
    today = date.today()
    role_codes = {role.code for role in current_user.roles}
    owner_filter = current_user.id if "sales" in role_codes and "admin" not in role_codes else None

    # 今日出行人数：travel_date=today 的业务单下游客总数
    today_visitors_stmt = (
        select(func.count(BookingTourist.id))
        .join(ServiceBooking, BookingTourist.booking_id == ServiceBooking.id)
        .where(ServiceBooking.travel_date == today)
    )
    if owner_filter:
        today_visitors_stmt = today_visitors_stmt.where(ServiceBooking.owner_user_id == owner_filter)
    today_visitors = int(db.scalar(today_visitors_stmt) or 0)

    # 待出票、处理中业务单数
    pending_stmt = select(func.count(ServiceBooking.id)).where(ServiceBooking.ticket_status == "pending")
    processing_stmt = select(func.count(ServiceBooking.id)).where(
        ServiceBooking.processing_status == "processing"
    )
    if owner_filter:
        pending_stmt = pending_stmt.where(ServiceBooking.owner_user_id == owner_filter)
        processing_stmt = processing_stmt.where(ServiceBooking.owner_user_id == owner_filter)
    pending_count = int(db.scalar(pending_stmt) or 0)
    processing_count = int(db.scalar(processing_stmt) or 0)

    # 景点数量
    scenic_count = int(db.scalar(select(func.count(ScenicSpot.id))) or 0)

    # 今日重点景点：按景点+日期聚合游客数（今日+明日）
    tomorrow = today + timedelta(days=1)
    spot_stats_stmt = (
        select(
            ScenicSpot.name.label("scenic_spot"),
            ServiceBooking.travel_date.label("travel_date"),
            func.count(BookingTourist.id).label("visitors"),
        )
        .select_from(ServiceBooking)
        .join(ScenicSpot, ServiceBooking.scenic_spot_id == ScenicSpot.id)
        .join(BookingTourist, BookingTourist.booking_id == ServiceBooking.id)
        .where(ServiceBooking.travel_date.in_([today, tomorrow]))
    )
    if owner_filter:
        spot_stats_stmt = spot_stats_stmt.where(ServiceBooking.owner_user_id == owner_filter)
    spot_stats_stmt = spot_stats_stmt.group_by(ScenicSpot.name, ServiceBooking.travel_date).order_by(
        func.count(BookingTourist.id).desc()
    )
    spot_rows = db.execute(spot_stats_stmt).all()
    spot_stats = [
        {"scenic_spot": r.scenic_spot, "travel_date": r.travel_date.isoformat(), "visitors": r.visitors}
        for r in spot_rows
    ]

    # 最近动态：booking_logs
    log_stmt = (
        select(BookingLog.created_at, BookingLog.action, ServiceBooking.booking_no, User.real_name)
        .select_from(BookingLog)
        .join(ServiceBooking, BookingLog.booking_id == ServiceBooking.id)
        .join(User, BookingLog.operator_id == User.id)
        .order_by(BookingLog.created_at.desc())
        .limit(15)
    )
    if owner_filter:
        log_stmt = log_stmt.where(ServiceBooking.owner_user_id == owner_filter)
    log_rows = db.execute(log_stmt).all()
    recent_activities = []
    action_labels = {
        "create_booking": "创建业务单",
        "update_booking": "更新业务单",
        "update_status": "更新状态",
        "update_tourist_ticket": "更新出票",
    }
    for row in log_rows:
        created_at, action, booking_no, op_name = row[0], row[1], row[2], row[3]
        action_label = action_labels.get(action, action)
        recent_activities.append({
            "text": f"{op_name} {action_label}（{booking_no}）",
            "timestamp": created_at.isoformat() if created_at else "",
        })

    return {
        "metrics": {
            "today_visitors": today_visitors,
            "pending_ticket_count": pending_count,
            "processing_count": processing_count,
            "scenic_spot_count": scenic_count,
        },
        "spot_stats": spot_stats,
        "recent_activities": recent_activities,
    }
