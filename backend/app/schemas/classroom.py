from pydantic import BaseModel, ConfigDict


class ClassroomBase(BaseModel):
    building_id: int
    room_number: str
    floor: int | None = None
    capacity: int
    equipment: list[str] = []


class ClassroomCreate(ClassroomBase):
    pass


class ClassroomUpdate(BaseModel):
    room_number: str | None = None
    floor: int | None = None
    capacity: int | None = None
    equipment: list[str] | None = None


class ClassroomRead(ClassroomBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
