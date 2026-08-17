from pydantic import BaseModel, ConfigDict

from app.models.building import BuildingCategory


class BuildingBase(BaseModel):
    name: str
    category: BuildingCategory
    description: str | None = None
    hours: str | None = None
    latitude: float
    longitude: float
    facilities: list[str] = []
    image_urls: list[str] = []


class BuildingCreate(BuildingBase):
    pass


class BuildingUpdate(BaseModel):
    name: str | None = None
    category: BuildingCategory | None = None
    description: str | None = None
    hours: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    facilities: list[str] | None = None
    image_urls: list[str] | None = None


class BuildingRead(BuildingBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
