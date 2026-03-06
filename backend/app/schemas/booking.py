from datetime import date, datetime

from pydantic import BaseModel, Field

from app.schemas.common import TimestampedSchema


class TouristBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    id_card_no: str = Field(min_length=15, max_length=18)
    mobile: str = Field(min_length=6, max_length=20)
    vehicle_no: str | None = Field(default=None, max_length=20)


class TouristCreate(TouristBase):
    ticket_status: str = "pending"
    ticket_screenshots: list[str] | None = None


class TouristRead(TimestampedSchema):
    booking_id: int
    name: str
    id_card_no: str
    mobile: str
    vehicle_no: str | None = None
    ticket_status: str = "pending"
    ticket_screenshots: list[str] = Field(default_factory=list)


class TouristTicketUpdate(BaseModel):
    ticket_status: str  # pending | issued
    ticket_screenshots: list[str] | None = None


class BookingCreate(BaseModel):
    scenic_spot_id: int
    travel_date: date
    ticket_status: str = "pending"
    processing_status: str = "new"
    owner_user_id: int | None = None
    source_channel: str = "manual"
    remark: str | None = None
    tourists: list[TouristCreate] = Field(default_factory=list, min_length=1)


class BookingUpdate(BaseModel):
    scenic_spot_id: int | None = None
    travel_date: date | None = None
    ticket_status: str | None = None
    processing_status: str | None = None
    owner_user_id: int | None = None
    source_channel: str | None = None
    remark: str | None = None


class BookingStatusUpdate(BaseModel):
    ticket_status: str | None = None
    processing_status: str | None = None
    remark: str | None = None


class BookingLogRead(TimestampedSchema):
    booking_id: int
    action: str
    old_value: str | None = None
    new_value: str | None = None
    operator_id: int
    operator_name: str | None = None
    remark: str | None = None


class BookingRead(TimestampedSchema):
    booking_no: str
    scenic_spot_id: int
    scenic_spot_name: str
    travel_date: date
    ticket_status: str
    processing_status: str
    owner_user_id: int
    owner_name: str
    source_channel: str
    remark: str | None = None
    tourists: list[TouristRead] = Field(default_factory=list)
    logs: list[BookingLogRead] = Field(default_factory=list)


class BookingListItemTourist(BaseModel):
    name: str
    id_card_no: str


class BookingListItem(BaseModel):
    id: int
    booking_no: str
    scenic_spot_id: int
    scenic_spot_name: str
    travel_date: date
    ticket_status: str
    ticket_issued_count: int  # 由游客出票状态实时计算
    processing_status: str
    owner_user_id: int
    owner_name: str
    created_by_name: str | None = None
    tourist_count: int
    tourists: list[BookingListItemTourist] = Field(default_factory=list)
    created_at: datetime


class BookingQuery(BaseModel):
    scenic_spot_id: int | None = None
    owner_user_id: int | None = None
    travel_date: date | None = None
    ticket_status: str | None = None
    processing_status: str | None = None
    keyword: str | None = None
    page: int = 1
    page_size: int = 20
