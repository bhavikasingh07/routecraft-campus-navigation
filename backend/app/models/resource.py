import enum

from sqlalchemy import Enum, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class ResourceCategory(str, enum.Enum):
    faculty_office = "faculty_office"
    lab = "lab"
    library = "library"
    cafeteria = "cafeteria"
    medical = "medical"
    sports = "sports"
    other = "other"


class Resource(TimestampMixin, Base):
    __tablename__ = "resources"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    category: Mapped[ResourceCategory] = mapped_column(
        Enum(ResourceCategory, native_enum=False), index=True
    )
    building_id: Mapped[int | None] = mapped_column(ForeignKey("buildings.id"), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    contact_info: Mapped[str | None] = mapped_column(String(255), nullable=True)

    building: Mapped["Building | None"] = relationship(back_populates="resources")
    bookmarks: Mapped[list["Bookmark"]] = relationship(back_populates="resource")


class Bookmark(TimestampMixin, Base):
    __tablename__ = "bookmarks"
    __table_args__ = (UniqueConstraint("user_id", "resource_id", name="uq_user_resource_bookmark"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    resource_id: Mapped[int] = mapped_column(ForeignKey("resources.id"), index=True)

    user: Mapped["User"] = relationship(back_populates="bookmarks")
    resource: Mapped["Resource"] = relationship(back_populates="bookmarks")
