from pydantic import BaseModel


class RoutePathResponse(BaseModel):
    from_building_id: int
    to_building_id: int
    path_node_ids: list[int]
    path_coordinates: list[tuple[float, float]]
    total_distance_meters: float
    estimated_time_minutes: float
