from pydantic import BaseModel


class DailyCount(BaseModel):
    date: str
    count: int


class CategoryBreakdown(BaseModel):
    category: str
    lost_count: int
    found_count: int


class RoomUtilization(BaseModel):
    room_number: str
    building_name: str
    booking_count: int


class AnalyticsSummary(BaseModel):
    total_users: int
    active_users_7d: int
    active_users_30d: int
    total_bookings: int
    total_event_registrations: int
    lost_items_count: int
    found_items_count: int
    resolution_rate: float
    bookings_over_time: list[DailyCount]
    event_registrations_over_time: list[DailyCount]
    lost_found_by_category: list[CategoryBreakdown]
    busiest_classrooms: list[RoomUtilization]
