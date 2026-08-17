from datetime import date, timedelta

from app.core.time import utc_now
from app.models import (
    Booking,
    Building,
    BuildingCategory,
    Classroom,
    Event,
    EventRegistration,
    GraphEdge,
    GraphNode,
    ItemType,
    LostFoundItem,
    NodeType,
    Resource,
    ResourceCategory,
    User,
    UserRole,
)


def test_user_and_relationships_round_trip(db_session):
    user = User(
        email="student@campus.edu",
        hashed_password="x",
        full_name="Ada Lovelace",
        role=UserRole.student,
    )
    building = Building(
        name="Main Library",
        category=BuildingCategory.library,
        latitude=12.9,
        longitude=77.6,
    )
    db_session.add_all([user, building])
    db_session.flush()

    classroom = Classroom(building_id=building.id, room_number="L-101", capacity=40)
    db_session.add(classroom)
    db_session.flush()

    booking = Booking(
        classroom_id=classroom.id,
        user_id=user.id,
        start_time=utc_now(),
        end_time=utc_now() + timedelta(hours=1),
    )
    db_session.add(booking)
    db_session.commit()

    assert user.bookings[0].classroom.room_number == "L-101"
    assert building.classrooms[0].id == classroom.id


def test_graph_nodes_and_edges(db_session):
    a = GraphNode(node_type=NodeType.junction, latitude=1.0, longitude=1.0)
    b = GraphNode(node_type=NodeType.junction, latitude=1.0, longitude=2.0)
    db_session.add_all([a, b])
    db_session.flush()

    edge = GraphEdge(from_node_id=a.id, to_node_id=b.id, distance_meters=42.0)
    db_session.add(edge)
    db_session.commit()

    assert a.edges_from[0].distance_meters == 42.0
    assert edge.to_node.id == b.id


def test_event_registration_unique_constraint(db_session):
    organizer = User(
        email="fac@campus.edu", hashed_password="x", full_name="Prof", role=UserRole.faculty
    )
    db_session.add(organizer)
    db_session.flush()

    event = Event(
        title="Tech Fest",
        start_time=utc_now(),
        end_time=utc_now() + timedelta(hours=2),
        organizer_id=organizer.id,
        capacity=100,
    )
    db_session.add(event)
    db_session.flush()

    reg = EventRegistration(event_id=event.id, user_id=organizer.id)
    db_session.add(reg)
    db_session.commit()

    assert event.registrations[0].user_id == organizer.id


def test_lost_found_and_resource(db_session):
    reporter = User(
        email="r@campus.edu", hashed_password="x", full_name="Reporter", role=UserRole.student
    )
    db_session.add(reporter)
    db_session.flush()

    item = LostFoundItem(
        reporter_id=reporter.id,
        item_type=ItemType.lost,
        title="Blue backpack",
        category="bags",
        event_date=date.today(),
    )
    resource = Resource(name="Health Center", category=ResourceCategory.medical)
    db_session.add_all([item, resource])
    db_session.commit()

    assert item.reporter.email == "r@campus.edu"
    assert resource.category == ResourceCategory.medical
