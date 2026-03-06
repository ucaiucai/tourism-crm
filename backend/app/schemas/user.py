from pydantic import BaseModel, Field

from app.schemas.common import TimestampedSchema


class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    real_name: str = Field(min_length=1, max_length=50)
    phone: str | None = Field(default=None, max_length=20)
    status: str = "enabled"
    role_codes: list[str] = []


class UserCreate(UserBase):
    password: str = Field(min_length=6, max_length=50)


class UserUpdate(BaseModel):
    real_name: str | None = Field(default=None, max_length=50)
    phone: str | None = Field(default=None, max_length=20)
    status: str | None = None
    role_codes: list[str] | None = None
    password: str | None = Field(default=None, min_length=6, max_length=50)


class UserRead(TimestampedSchema):
    username: str
    real_name: str
    phone: str | None = None
    status: str
    role_codes: list[str] = []
