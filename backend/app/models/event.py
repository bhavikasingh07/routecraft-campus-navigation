import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class RegistrationStatus(str, enum.Enum):
    registered = "registered"
    cancelled = "cancelled"


class Event(TimestampMixin, Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_time: Mapped[datetime] = mapped_column(DateTime)
    end_time: Mapped[datetime] = mapped_column(DateTime)
    building_id: Mapped[int | None] = mapped_column(
        ForeignKey("buildings.id"), nullable=True
    )
    venue_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    organizer_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    department: Mapped[str | None] = mapped_column(String(255), nullable=True)
    capacity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    building: Mapped["Building | None"] = relationship()
    organizer: Mapped["User"] = relationship(back_populates="organized_events")
    registrations: Mapped[list["EventRegistration"]] = relationship(
        back_populates="event", cascade="all, delete-orphan"
    )
    favorites: Mapped[list["EventFavorite"]] = relationship(
        back_populates="event", cascade="all, delete-orphan"
    )

    @property
    def registered_count(self) -> int:
        return sum(
            1 for r in self.registrations if r.status == RegistrationStatus.registered
        )

    @property
    def organizer_name(self) -> str:
        return self.organizer.full_name


class EventRegistration(TimestampMixin, Base):
    __tablename__ = "event_registrations"
    __table_args__ = (UniqueConstraint("event_id", "user_id", name="uq_event_user_registration"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[RegistrationStatus] = mapped_column(
        Enum(RegistrationStatus, native_enum=False), default=RegistrationStatus.registered
    )

    event: Mapped["Event"] = relationship(back_populates="registrations")
    user: Mapped["User"] = relationship(back_populates="event_registrations")


class EventFavorite(TimestampMixin, Base):
    __tablename__ = "event_favorites"
    __table_args__ = (UniqueConstraint("event_id", "user_id", name="uq_event_user_favorite"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)

    event: Mapped["Event"] = relationship(back_populates="favorites")
    user: Mapped["User"] = relationship(back_populates="event_favorites")
