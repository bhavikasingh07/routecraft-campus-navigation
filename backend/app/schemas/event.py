from pydantic import BaseModel, ConfigDict, model_validator

from app.schemas.common import NaiveUTCDatetime


class EventBase(BaseModel):
    title: str
    description: str | None = None
    start_time: NaiveUTCDatetime
    end_time: NaiveUTCDatetime
    building_id: int | None = None
    venue_name: str | None = None
    department: str | None = None
    capacity: int | None = None
    image_url: str | None = None

    @model_validator(mode="after")
    def check_time_order(self) -> "EventBase":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    start_time: NaiveUTCDatetime | None = None
    end_time: NaiveUTCDatetime | None = None
    building_id: int | None = None
    venue_name: str | None = None
    department: str | None = None
    capacity: int | None = None
    image_url: str | None = None


class EventRead(EventBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organizer_id: int
    organizer_name: str
    registered_count: int
