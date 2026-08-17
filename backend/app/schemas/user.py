from pydantic import BaseModel, ConfigDict

from app.models.user import UserRole


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    role: UserRole
    department: str | None
    profile_image_url: str | None
    is_active: bool


class UserProfileUpdate(BaseModel):
    full_name: str | None = None
    department: str | None = None
