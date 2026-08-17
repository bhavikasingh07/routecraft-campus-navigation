import enum

from sqlalchemy import Boolean, Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class UserRole(str, enum.Enum):
    student = "student"
    faculty = "faculty"
    admin = "admin"


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, native_enum=False), default=UserRole.student, index=True
    )
    department: Mapped[str | None] = mapped_column(String(255), nullable=True)
    profile_image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    bookings: Mapped[list["Booking"]] = relationship(back_populates="user")
    organized_events: Mapped[list["Event"]] = relationship(back_populates="organizer")
    event_registrations: Mapped[list["EventRegistration"]] = relationship(
        back_populates="user"
    )
    event_favorites: Mapped[list["EventFavorite"]] = relationship(
        back_populates="user"
    )
    lost_found_reports: Mapped[list["LostFoundItem"]] = relationship(
        back_populates="reporter"
    )
    bookmarks: Mapped[list["Bookmark"]] = relationship(back_populates="user")
