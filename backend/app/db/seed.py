"""Seeds a realistic demo campus: buildings, a routable path graph, classrooms,
users, events, resources, sample bookings, and lost & found items.

Run with: python -m app.db.seed
"""

from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.algorithms.graph import haversine_distance, offset_latlng
from app.core.security import hash_password
from app.core.time import utc_now
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import (
    Booking,
    Building,
    Classroom,
    Event,
    GraphEdge,
    GraphNode,
    ItemType,
    LostFoundItem,
    NodeType,
    Resource,
    User,
    UserRole,
)

CAMPUS_ORIGIN = (12.9716, 77.5946)  # (lat, lng)

BUILDINGS = [
    dict(
        key="library",
        name="Main Library",
        category="library",
        x=30,
        y=40,
        description="Four floors of reading rooms, silent study zones, and the campus's largest periodicals collection.",
        hours="8:00 AM - 10:00 PM",
        facilities=["Wi-Fi", "Reading Rooms", "Printing", "Silent Zones"],
    ),
    dict(
        key="cafeteria",
        name="Central Cafeteria",
        category="cafeteria",
        x=150,
        y=40,
        description="The main dining hall, serving breakfast through dinner with multiple food counters.",
        hours="7:00 AM - 9:00 PM",
        facilities=["Seating for 400", "Multiple Cuisines", "Wi-Fi"],
    ),
    dict(
        key="eng_block",
        name="Engineering Block A",
        category="academic",
        x=300,
        y=40,
        description="Core engineering lecture halls and department offices.",
        hours="8:00 AM - 8:00 PM",
        facilities=["Lecture Halls", "Elevators", "Wi-Fi"],
    ),
    dict(
        key="cs_block",
        name="Computer Science Block",
        category="academic",
        x=450,
        y=40,
        description="Home to the CS department, teaching labs, and the robotics club.",
        hours="8:00 AM - 9:00 PM",
        facilities=["Computer Labs", "Wi-Fi", "Vending"],
    ),
    dict(
        key="physics_lab",
        name="Physics Laboratory",
        category="lab",
        x=150,
        y=190,
        description="Undergraduate and research physics labs.",
        hours="9:00 AM - 6:00 PM",
        facilities=["Lab Benches", "Safety Equipment"],
    ),
    dict(
        key="chem_lab",
        name="Chemistry Laboratory",
        category="lab",
        x=300,
        y=190,
        description="Wet labs for chemistry coursework and research.",
        hours="9:00 AM - 6:00 PM",
        facilities=["Fume Hoods", "Safety Showers"],
    ),
    dict(
        key="auditorium",
        name="Vivekananda Auditorium",
        category="auditorium",
        x=-40,
        y=150,
        description="800-seat auditorium for fests, talks, and convocation.",
        hours="Event hours",
        facilities=["800 Seats", "AV System", "Green Room"],
    ),
    dict(
        key="boys_hostel",
        name="Boys Hostel Block",
        category="hostel",
        x=-40,
        y=-150,
        description="Undergraduate residence hall, north wing.",
        hours="24 hours",
        facilities=["Wi-Fi", "Laundry", "Common Room"],
    ),
    dict(
        key="girls_hostel",
        name="Girls Hostel Block",
        category="hostel",
        x=150,
        y=-190,
        description="Undergraduate residence hall, south wing.",
        hours="24 hours",
        facilities=["Wi-Fi", "Laundry", "Common Room"],
    ),
    dict(
        key="sports_complex",
        name="Sports Complex",
        category="sports",
        x=300,
        y=-190,
        description="Indoor courts, gym, and swimming pool.",
        hours="6:00 AM - 9:00 PM",
        facilities=["Gym", "Indoor Courts", "Pool"],
    ),
    dict(
        key="cricket_ground",
        name="Cricket Ground",
        category="sports",
        x=350,
        y=-230,
        description="Full-size cricket ground and running track.",
        hours="6:00 AM - 7:00 PM",
        facilities=["Cricket Pitch", "Running Track", "Floodlights"],
    ),
    dict(
        key="parking_a",
        name="Parking Lot A",
        category="parking",
        x=180,
        y=-20,
        description="Main visitor and staff parking near the academic core.",
        hours="24 hours",
        facilities=["200 Spots", "CCTV"],
    ),
    dict(
        key="parking_b",
        name="Parking Lot B",
        category="parking",
        x=-70,
        y=-180,
        description="Hostel-side two-wheeler and staff parking.",
        hours="24 hours",
        facilities=["150 Spots", "CCTV"],
    ),
    dict(
        key="admin_block",
        name="Administration Block",
        category="academic",
        x=-30,
        y=30,
        description="Registrar, admissions, accounts, and the Dean's office.",
        hours="9:00 AM - 5:00 PM",
        facilities=["Reception", "Wi-Fi"],
    ),
]

JUNCTIONS = [
    dict(key="j1", x=0, y=0),
    dict(key="j2", x=150, y=0),
    dict(key="j3", x=300, y=0),
    dict(key="j4", x=450, y=0),
    dict(key="j5", x=0, y=150),
    dict(key="j6", x=150, y=150),
    dict(key="j7", x=300, y=150),
    dict(key="j8", x=0, y=-150),
    dict(key="j9", x=150, y=-150),
    dict(key="j10", x=300, y=-150),
]

EDGES = [
    # spine
    ("j1", "j2"), ("j2", "j3"), ("j3", "j4"),
    # upper cross paths
    ("j1", "j5"), ("j5", "j6"), ("j6", "j7"), ("j2", "j6"), ("j3", "j7"),
    # lower cross paths
    ("j1", "j8"), ("j8", "j9"), ("j9", "j10"), ("j2", "j9"), ("j3", "j10"),
    # building spurs
    ("library", "j1"),
    ("cafeteria", "j2"),
    ("eng_block", "j3"),
    ("cs_block", "j4"),
    ("physics_lab", "j6"),
    ("chem_lab", "j7"),
    ("auditorium", "j5"),
    ("boys_hostel", "j8"),
    ("girls_hostel", "j9"),
    ("sports_complex", "j10"),
    ("cricket_ground", "sports_complex"),
    ("parking_a", "j2"),
    ("parking_b", "j8"),
    ("admin_block", "j1"),
]

CLASSROOMS = [
    dict(building="eng_block", room_number="E-101", floor=1, capacity=60, equipment=["Projector", "Whiteboard"]),
    dict(building="eng_block", room_number="E-102", floor=1, capacity=45, equipment=["Projector"]),
    dict(building="eng_block", room_number="E-201", floor=2, capacity=80, equipment=["Projector", "Mic System"]),
    dict(building="cs_block", room_number="CS-101", floor=1, capacity=40, equipment=["Projector", "Whiteboard"]),
    dict(building="cs_block", room_number="CS-102", floor=1, capacity=50, equipment=["Projector"]),
    dict(building="cs_block", room_number="CS-Lab1", floor=2, capacity=30, equipment=["Computers", "Projector"]),
    dict(building="physics_lab", room_number="PHY-Lab1", floor=1, capacity=25, equipment=["Lab Benches"]),
    dict(building="physics_lab", room_number="PHY-Lab2", floor=1, capacity=25, equipment=["Lab Benches"]),
    dict(building="chem_lab", room_number="CHEM-Lab1", floor=1, capacity=25, equipment=["Fume Hoods"]),
    dict(building="chem_lab", room_number="CHEM-Lab2", floor=1, capacity=25, equipment=["Fume Hoods"]),
    dict(building="library", room_number="Study Room A", floor=1, capacity=12, equipment=["Whiteboard"]),
    dict(building="library", room_number="Study Room B", floor=1, capacity=12, equipment=["Whiteboard"]),
]


def seed(db: Session) -> None:
    if db.query(Building).count() > 0:
        print("Database already seeded — skipping.")
        return

    # --- Users ---
    admin = User(
        email="admin@routecraft.edu",
        hashed_password=hash_password("admin123"),
        full_name="Priya Sharma",
        role=UserRole.admin,
        department="Administration",
    )
    faculty = User(
        email="faculty@routecraft.edu",
        hashed_password=hash_password("faculty123"),
        full_name="Dr. Ravi Kumar",
        role=UserRole.faculty,
        department="Computer Science",
    )
    student = User(
        email="student@routecraft.edu",
        hashed_password=hash_password("student123"),
        full_name="Bhavika",
        role=UserRole.student,
        department="Computer Science",
    )
    student2 = User(
        email="student2@routecraft.edu",
        hashed_password=hash_password("student123"),
        full_name="Karan Mehta",
        role=UserRole.student,
        department="Mechanical Engineering",
    )
    db.add_all([admin, faculty, student, student2])
    db.flush()

    # --- Buildings + their graph nodes ---
    building_rows: dict[str, Building] = {}
    node_rows: dict[str, GraphNode] = {}

    for b in BUILDINGS:
        lat, lng = offset_latlng(*CAMPUS_ORIGIN, b["x"], b["y"])
        building = Building(
            name=b["name"],
            category=b["category"],
            description=b["description"],
            hours=b["hours"],
            latitude=lat,
            longitude=lng,
            facilities=b["facilities"],
            image_urls=[],
        )
        db.add(building)
        db.flush()
        building_rows[b["key"]] = building

        node = GraphNode(
            name=b["name"], node_type=NodeType.building, latitude=lat, longitude=lng,
            building_id=building.id,
        )
        db.add(node)
        db.flush()
        node_rows[b["key"]] = node

    # --- Junctions (path intersections, not buildings) ---
    for j in JUNCTIONS:
        lat, lng = offset_latlng(*CAMPUS_ORIGIN, j["x"], j["y"])
        node = GraphNode(name=None, node_type=NodeType.junction, latitude=lat, longitude=lng)
        db.add(node)
        db.flush()
        node_rows[j["key"]] = node

    # --- Edges (bidirectional; real distance via haversine) ---
    for from_key, to_key in EDGES:
        from_node = node_rows[from_key]
        to_node = node_rows[to_key]
        distance = haversine_distance(
            from_node.latitude, from_node.longitude, to_node.latitude, to_node.longitude
        )
        db.add(
            GraphEdge(
                from_node_id=from_node.id,
                to_node_id=to_node.id,
                distance_meters=round(distance, 1),
                bidirectional=True,
            )
        )

    # --- Classrooms ---
    classroom_rows: list[Classroom] = []
    for c in CLASSROOMS:
        classroom = Classroom(
            building_id=building_rows[c["building"]].id,
            room_number=c["room_number"],
            floor=c["floor"],
            capacity=c["capacity"],
            equipment=c["equipment"],
        )
        db.add(classroom)
        classroom_rows.append(classroom)
    db.flush()

    # --- Events ---
    now = utc_now()
    events = [
        Event(
            title="AI & Robotics Symposium",
            description="Guest talks from industry researchers on applied AI and robotics.",
            start_time=now + timedelta(days=3, hours=10),
            end_time=now + timedelta(days=3, hours=13),
            building_id=building_rows["auditorium"].id,
            organizer_id=faculty.id,
            department="Computer Science",
            capacity=300,
        ),
        Event(
            title="Inter-Department Cricket Finals",
            description="Season finale — Engineering vs. Sciences.",
            start_time=now + timedelta(days=5, hours=15),
            end_time=now + timedelta(days=5, hours=18),
            building_id=building_rows["cricket_ground"].id,
            organizer_id=admin.id,
            department="Sports",
            capacity=None,
        ),
        Event(
            title="Hack Night: Campus Systems",
            description="Build-a-thon focused on student-facing campus tools.",
            start_time=now + timedelta(days=7, hours=18),
            end_time=now + timedelta(days=7, hours=23),
            building_id=building_rows["cs_block"].id,
            organizer_id=faculty.id,
            department="Computer Science",
            capacity=60,
        ),
        Event(
            title="Freshers' Orientation",
            description="Welcome session and campus tour for new students.",
            start_time=now + timedelta(days=1, hours=9),
            end_time=now + timedelta(days=1, hours=12),
            building_id=building_rows["auditorium"].id,
            organizer_id=admin.id,
            department="Administration",
            capacity=500,
        ),
        Event(
            title="Chemistry Department Open Lab",
            description="Hands-on demonstrations for prospective majors.",
            start_time=now + timedelta(days=4, hours=14),
            end_time=now + timedelta(days=4, hours=16),
            building_id=building_rows["chem_lab"].id,
            organizer_id=faculty.id,
            department="Chemistry",
            capacity=30,
        ),
    ]
    db.add_all(events)
    db.flush()

    # --- Resources ---
    resources = [
        Resource(
            name="Student Health Center",
            category="medical",
            building_id=building_rows["admin_block"].id,
            description="Walk-in clinic and first aid.",
            contact_info="health@routecraft.edu",
        ),
        Resource(
            name="Dr. Ravi Kumar — Faculty Office",
            category="faculty_office",
            building_id=building_rows["cs_block"].id,
            description="Computer Science department, Room CS-310.",
            contact_info="faculty@routecraft.edu",
        ),
        Resource(
            name="Main Library Help Desk",
            category="library",
            building_id=building_rows["library"].id,
            description="Circulation, inter-library loans, and research help.",
        ),
        Resource(
            name="Central Cafeteria",
            category="cafeteria",
            building_id=building_rows["cafeteria"].id,
            description="Main dining hall.",
        ),
        Resource(
            name="Sports Complex Front Desk",
            category="sports",
            building_id=building_rows["sports_complex"].id,
            description="Equipment rental and facility bookings.",
        ),
        Resource(
            name="Physics Teaching Labs",
            category="lab",
            building_id=building_rows["physics_lab"].id,
            description="Undergraduate lab sessions and equipment checkout.",
        ),
    ]
    db.add_all(resources)

    # --- Sample bookings (for dashboard demo data) ---
    db.add(
        Booking(
            classroom_id=classroom_rows[0].id,
            user_id=student.id,
            start_time=now + timedelta(days=1, hours=15),
            end_time=now + timedelta(days=1, hours=16),
            purpose="Study group",
        )
    )

    # --- Lost & Found ---
    db.add_all(
        [
            LostFoundItem(
                reporter_id=student.id,
                item_type=ItemType.lost,
                title="Blue backpack",
                description="Navy blue backpack with a laptop sleeve, left near the library.",
                category="bags",
                location_description="Main Library, 2nd floor",
                event_date=date.today() - timedelta(days=1),
            ),
            LostFoundItem(
                reporter_id=student2.id,
                item_type=ItemType.found,
                title="Student ID card",
                description="Found near the cafeteria entrance.",
                category="documents",
                location_description="Central Cafeteria",
                event_date=date.today(),
            ),
            LostFoundItem(
                reporter_id=student.id,
                item_type=ItemType.lost,
                title="Silver water bottle",
                category="accessories",
                location_description="Sports Complex",
                event_date=date.today() - timedelta(days=2),
            ),
        ]
    )

    db.commit()
    print(
        f"Seeded {len(BUILDINGS)} buildings, {len(JUNCTIONS)} junctions, "
        f"{len(EDGES)} edges, {len(CLASSROOMS)} classrooms, {len(events)} events, "
        f"{len(resources)} resources, 4 users."
    )


if __name__ == "__main__":
    Base.metadata.create_all(engine)
    session = SessionLocal()
    try:
        seed(session)
    finally:
        session.close()
