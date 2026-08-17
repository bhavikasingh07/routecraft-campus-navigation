from datetime import date

from pydantic import BaseModel, ConfigDict

from app.models.lostfound import ItemStatus, ItemType


class LostFoundCreate(BaseModel):
    item_type: ItemType
    title: str
    description: str | None = None
    category: str
    location_description: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    event_date: date


class LostFoundRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reporter_id: int
    item_type: ItemType
    title: str
    description: str | None
    category: str
    image_url: str | None
    location_description: str | None
    latitude: float | None
    longitude: float | None
    event_date: date
    status: ItemStatus
