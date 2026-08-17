from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.algorithms.dijkstra import NoPathError, build_adjacency_list, shortest_path
from app.models.building import Building
from app.models.graph import GraphEdge, GraphNode
from app.schemas.route import RoutePathResponse

WALKING_SPEED_M_PER_S = 1.4


def _building_node_id(db: Session, building_id: int) -> int:
    building = db.get(Building, building_id)
    if not building:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Building {building_id} not found")
    if not building.graph_node:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            f"Building {building_id} has no routable graph node",
        )
    return building.graph_node.id


def get_shortest_path(db: Session, from_building_id: int, to_building_id: int) -> RoutePathResponse:
    source_id = _building_node_id(db, from_building_id)
    target_id = _building_node_id(db, to_building_id)

    edge_rows = db.scalars(select(GraphEdge)).all()
    edges = [
        (e.from_node_id, e.to_node_id, e.distance_meters, e.bidirectional) for e in edge_rows
    ]
    graph = build_adjacency_list(edges)

    try:
        path_node_ids, total_distance = shortest_path(graph, source_id, target_id)
    except NoPathError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc

    nodes = db.scalars(select(GraphNode).where(GraphNode.id.in_(path_node_ids))).all()
    nodes_by_id = {n.id: n for n in nodes}
    coordinates = [
        (nodes_by_id[node_id].latitude, nodes_by_id[node_id].longitude)
        for node_id in path_node_ids
    ]

    return RoutePathResponse(
        from_building_id=from_building_id,
        to_building_id=to_building_id,
        path_node_ids=path_node_ids,
        path_coordinates=coordinates,
        total_distance_meters=round(total_distance, 1),
        estimated_time_minutes=round(total_distance / WALKING_SPEED_M_PER_S / 60, 1),
    )
