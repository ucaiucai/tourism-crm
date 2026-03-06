import json
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.booking_log import BookingLog
from app.models.booking_tourist import BookingTourist
from app.models.role import Role
from app.models.scenic_spot import ScenicSpot
from app.models.service_booking import ServiceBooking
from app.models.user import User
from app.services.booking_log_service import add_booking_log


def _create_roles(db: Session) -> dict[str, Role]:
    role_specs = [
        (1, "系统管理员", "admin"),
        (2, "内勤处理", "operator"),
        (3, "业务员", "sales"),
        (4, "只读人员", "viewer"),
    ]
    roles: dict[str, Role] = {}
    for role_id, name, code in role_specs:
        role = db.scalar(select(Role).where(Role.code == code))
        if not role:
            role = Role(id=role_id, name=name, code=code)
            db.add(role)
            db.flush()
        else:
            role.name = name
        roles[code] = role
    return roles


def _create_users(db: Session, roles: dict[str, Role]) -> dict[str, User]:
    demo_users = [
        (1, "admin", "系统管理员", "13800000000", ["admin"]),
        (2, "operator_wang", "王俊", "13800000002", ["operator"]),
        (3, "sales_li", "李婷", "13800000001", ["sales"]),
        (4, "viewer_chen", "陈晨", "13800000003", ["viewer"]),
    ]

    users: dict[str, User] = {}
    password_hash = get_password_hash("123456")
    for user_id, username, real_name, phone, role_codes in demo_users:
        user = db.scalar(select(User).where(User.username == username))
        if not user:
            user = User(
                id=user_id,
                username=username,
                password_hash=password_hash,
                real_name=real_name,
                phone=phone,
                status="enabled",
            )
            db.add(user)
            db.flush()
        else:
            user.real_name = real_name
            user.phone = phone
            user.status = "enabled"
            user.password_hash = password_hash
        user.roles = [roles[role_code] for role_code in role_codes]
        users[username] = user
    return users


def _create_scenic_spots(db: Session) -> dict[str, ScenicSpot]:
    spots = [
        (1, "杭州西湖", "杭州", "杭州市西湖区龙井路1号", "陈经理", "0571-88888888"),
        (2, "千岛湖", "杭州", "淳安县千岛湖镇梦姑路", "王经理", "0571-66666666"),
        (3, "乌镇", "嘉兴", "桐乡市石佛南路18号", "周经理", "0573-66666666"),
    ]

    scenic_spots: dict[str, ScenicSpot] = {}
    for spot_id, name, city, address, contact_person, contact_phone in spots:
        scenic_spot = db.scalar(select(ScenicSpot).where(ScenicSpot.id == spot_id))
        if not scenic_spot:
            scenic_spot = ScenicSpot(
                id=spot_id,
                name=name,
                city=city,
                address=address,
                contact_person=contact_person,
                contact_phone=contact_phone,
                status="enabled",
            )
            db.add(scenic_spot)
            db.flush()
        else:
            scenic_spot.name = name
            scenic_spot.city = city
            scenic_spot.address = address
            scenic_spot.contact_person = contact_person
            scenic_spot.contact_phone = contact_phone
            scenic_spot.status = "enabled"
        scenic_spots[name] = scenic_spot
    return scenic_spots


def seed_demo_data(db: Session) -> None:
    roles = _create_roles(db)
    users = _create_users(db, roles)
    scenic_spots = _create_scenic_spots(db)

    bookings = [
        {
            "id": 1,
            "booking_no": "BK202603060001",
            "scenic_spot": scenic_spots["杭州西湖"],
            "travel_date": date.today(),
            "ticket_status": "issued",
            "processing_status": "done",
            "owner": users["sales_li"],
            "creator": users["sales_li"],
            "remark": "已完成出票并短信通知游客。",
            "tourists": [
                ("张三", "330101199001011234", "13800000011", "浙A12345", "issued", []),
                ("李四", "330101199202023456", "13800000012", None, "issued", []),
            ],
        },
        {
            "id": 2,
            "booking_no": "BK202603060002",
            "scenic_spot": scenic_spots["千岛湖"],
            "travel_date": date.today() + timedelta(days=1),
            "ticket_status": "pending",
            "processing_status": "processing",
            "owner": users["operator_wang"],
            "creator": users["operator_wang"],
            "remark": "待景区确认团体票。",
            "tourists": [
                ("王五", "330101199303034567", "13800000013", None, "pending", []),
            ],
        },
    ]

    for item in bookings:
        booking = db.scalar(select(ServiceBooking).where(ServiceBooking.id == item["id"]))
        if not booking:
            booking = ServiceBooking(id=item["id"], booking_no=item["booking_no"])
            db.add(booking)
            db.flush()

        booking.booking_no = item["booking_no"]
        booking.scenic_spot_id = item["scenic_spot"].id
        booking.travel_date = item["travel_date"]
        booking.ticket_status = item["ticket_status"]
        booking.processing_status = item["processing_status"]
        booking.owner_user_id = item["owner"].id
        booking.created_by_user_id = item.get("creator", item["owner"]).id
        booking.source_channel = "manual"
        booking.remark = item["remark"]

        booking.tourists.clear()
        for t in item["tourists"]:
            name, id_card_no, mobile, vehicle_no = t[0], t[1], t[2], t[3]
            ticket_status = t[4] if len(t) >= 5 else "pending"
            ticket_screenshots = t[5] if len(t) >= 6 else []
            booking.tourists.append(
                BookingTourist(
                    name=name,
                    id_card_no=id_card_no,
                    mobile=mobile,
                    vehicle_no=vehicle_no,
                    ticket_status=ticket_status,
                    ticket_screenshots=json.dumps(ticket_screenshots) if ticket_screenshots else None,
                )
            )

        if not booking.logs:
            add_booking_log(
                db=db,
                booking=booking,
                operator=item["owner"],
                action="create_booking",
                new_value={"booking_no": booking.booking_no},
                remark="初始化演示数据",
            )
        else:
            create_log = db.scalar(
                select(BookingLog).where(
                    BookingLog.booking_id == booking.id,
                    BookingLog.action == "create_booking",
                )
            )
            if create_log:
                create_log.operator_id = item["owner"].id
                create_log.new_value = json.dumps({"booking_no": booking.booking_no}, ensure_ascii=False)
                create_log.remark = "初始化演示数据"

    db.commit()
