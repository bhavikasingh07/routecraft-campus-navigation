from app.models import Building, GraphEdge, GraphNode, NodeType


def _make_building_with_node(db_session, name, lat, lng):
    building = Building(name=name, category="academic", latitude=lat, longitude=lng)
    db_session.add(building)
    db_session.flush()
    node = GraphNode(
        name=name, node_type=NodeType.building, latitude=lat, longitude=lng,
        building_id=building.id,
    )
    db_session.add(node)
    db_session.flush()
    return building, node


def test_shortest_path_between_buildings(client, db_session):
    library, library_node = _make_building_with_node(db_session, "Library", 10.0, 10.0)
    junction = GraphNode(node_type=NodeType.junction, latitude=10.0005, longitude=10.0005)
    db_session.add(junction)
    db_session.flush()
    gym, gym_node = _make_building_with_node(db_session, "Gym", 10.001, 10.001)

    db_session.add_all(
        [
            GraphEdge(from_node_id=library_node.id, to_node_id=junction.id, distance_meters=80.0),
            GraphEdge(from_node_id=junction.id, to_node_id=gym_node.id, distance_meters=80.0),
            # a long direct alternative, so the algorithm must actually pick the shorter route
            GraphEdge(
                from_node_id=library_node.id, to_node_id=gym_node.id, distance_meters=500.0
            ),
        ]
    )
    db_session.commit()

    response = client.get(
        "/api/routes/shortest-path", params={"from": library.id, "to": gym.id}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["path_node_ids"] == [library_node.id, junction.id, gym_node.id]
    assert body["total_distance_meters"] == 160.0
    assert body["estimated_time_minutes"] == round(160.0 / 1.4 / 60, 1)
    assert len(body["path_coordinates"]) == 3


def test_shortest_path_no_route(client, db_session):
    a, a_node = _make_building_with_node(db_session, "A", 1.0, 1.0)
    b, b_node = _make_building_with_node(db_session, "B", 2.0, 2.0)
    db_session.commit()

    response = client.get("/api/routes/shortest-path", params={"from": a.id, "to": b.id})
    assert response.status_code == 404


def test_shortest_path_unknown_building(client):
    response = client.get("/api/routes/shortest-path", params={"from": 999, "to": 998})
    assert response.status_code == 404
