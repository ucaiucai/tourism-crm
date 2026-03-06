from pydantic import BaseModel, Field

from app.schemas.common import TimestampedSchema


class ScenicSpotBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    city: str | None = Field(default=None, max_length=50)
    address: str | None = Field(default=None, max_length=255)
    contact_person: str | None = Field(default=None, max_length=50)
    contact_phone: str | None = Field(default=None, max_length=20)
    status: str = "enabled"


class ScenicSpotCreate(ScenicSpotBase):
    pass


class ScenicSpotUpdate(BaseModel):
    city: str | None = Field(default=None, max_length=50)
    address: str | None = Field(default=None, max_length=255)
    contact_person: str | None = Field(default=None, max_length=50)
    contact_phone: str | None = Field(default=None, max_length=20)
    status: str | None = None


class ScenicSpotRead(TimestampedSchema):
    name: str
    city: str | None = None
    address: str | None = None
    contact_person: str | None = None
    contact_phone: str | None = None
    status: str
