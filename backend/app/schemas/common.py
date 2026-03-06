from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

SchemaType = TypeVar("SchemaType")


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TimestampedSchema(ORMModel):
    id: int
    created_at: datetime
    updated_at: datetime


class PageResponse(BaseModel, Generic[SchemaType]):
    total: int
    items: list[SchemaType]


class DictOption(BaseModel):
    label: str
    value: str
