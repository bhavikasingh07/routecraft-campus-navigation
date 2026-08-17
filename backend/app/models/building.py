import enum

from sqlalchemy import JSON, Enum, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class BuildingCategory(str, enum.Enum):
    academic = "academic"
    lab = "lab"
    library = "library"
    cafeteria = "cafeteria"
    auditorium = "auditorium"
    hostel = "hostel"
    parking = "parking"
    sports = "sports"


class Building(TimestampMixin, Base):
    __tablename__ = "buildings"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    category: Mapped[BuildingCategory] = mapped_column(
        Enum(BuildingCategory, native_enum=False), index=True
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    hours: Mapped[str | None] = mapped_column(String(255), nullable=True)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    facilities: Mapped[list[str]] = mapped_column(JSON, default=list)
    image_urls: Mapped[list[str]] = mapped_column(JSON, default=list)

    graph_node: Mapped["GraphNode | None"] = relationship(back_populates="building")
    classrooms: Mapped[list["Classroom"]] = relationship(back_populates="building")
    resources: Mapped[list["Resource"]] = relationship(back_populates="building")
