from datetime import datetime

from pydantic import BaseModel, ConfigDict, model_validator

from app.models.booking import BookingStatus
from app.schemas.common import NaiveUTCDatetime


class BookingCreate(BaseModel):
    classroom_id: int
    start_time: NaiveUTCDatetime
    end_time: NaiveUTCDatetime
    purpose: str | None = None

    @model_validator(mode="after")
    def check_time_order(self) -> "BookingCreate":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class BookingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    classroom_id: int
    user_id: int
    start_time: datetime
    end_time: datetime
    purpose: str | None
    status: BookingStatus
