from pydantic import BaseModel, ConfigDict

from app.models.resource import ResourceCategory


class ResourceBase(BaseModel):
    name: str
    category: ResourceCategory
    building_id: int | None = None
    description: str | None = None
    contact_info: str | None = None


class ResourceCreate(ResourceBase):
    pass


class ResourceUpdate(BaseModel):
    name: str | None = None
    category: ResourceCategory | None = None
    building_id: int | None = None
    description: str | None = None
    contact_info: str | None = None


class ResourceRead(ResourceBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
