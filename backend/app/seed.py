from datetime import UTC, datetime, timedelta

from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.models import Asset, Comment, Employee, Engineer, ServiceRequest

DEPARTMENTS = [
    "Software Development",
    "Human Resources",
    "Finance",
    "Administration",
    "Technical Support",
]

ASSET_TYPES = ["Laptop", "Desktop", "Monitor", "Printer", "Networking"]

ISSUE_TEMPLATES = [
    ("Laptop not starting", "Laptop fails to power on even when connected to AC adapter.", "High"),
    (
        "Display flickering",
        "External monitor flickers intermittently during video calls.",
        "Medium",
    ),
    ("Paper jam in printer", "Department laser printer repeatedly jams on tray 2.", "Low"),
    (
        "Network unavailable",
        "Workstation loses Ethernet and Wi-Fi connectivity randomly.",
        "Critical",
    ),
    ("Battery draining fast", "Laptop battery drops from 100% to 15% within 30 minutes.", "Medium"),
    ("Laptop overheating", "Laptop shuts down automatically after 20 minutes of usage.", "High"),
    ("Software installation", "Need IDE and Docker Desktop installed with admin approval.", "Low"),
    ("VPN connection failure", "Corporate VPN client fails with TLS handshake timeout.", "High"),
    ("Keyboard not working", "Several keys on the laptop keyboard are unresponsive.", "Medium"),
    ("System crash BSOD", "Workstation crashes with blue screen during builds.", "Critical"),
]


def seed_database() -> None:
    """Populate database with 20 employees, 5 engineers, 20 assets, 50 requests, and 35 comments."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Employee).count() >= 20:
            print("Database already seeded.")
            return

        default_pw_hash = hash_password("SmartFix@2026")
        base_time = datetime(2026, 11, 1, 9, 0, tzinfo=UTC)

        employee_names = [
            "Rahul Sharma", "Priya Nair", "Arjun Mehta", "Sneha Patel", "Kiran Rao",
            "Vikram Singh", "Ananya Iyer", "Rohan Verma", "Meera Joshi", "Siddharth Gupta",
            "Kavya Reddy", "Aditya Kulkarni", "Neha Kapoor", "Varun Desai", "Pooja Menon",
            "Nikhil Bansal", "Divya Krishnan", "Harsh Agarwal", "Tanvi Malhotra", "Suresh Babu",
        ]

        employees: list[Employee] = []
        assets: list[Asset] = []
        for idx, name in enumerate(employee_names, start=1):
            emp_id = f"EMP{100 + idx}"
            emp = Employee(
                employee_id=emp_id,
                name=name,
                email=f"{name.lower().replace(' ', '.')}@smartfix.com",
                department=DEPARTMENTS[(idx - 1) % len(DEPARTMENTS)],
                password_hash=default_pw_hash,
                created_at=base_time + timedelta(hours=idx),
            )
            employees.append(emp)

            asset_type = ASSET_TYPES[(idx - 1) % len(ASSET_TYPES)]
            asset_prefix = asset_type[:3].upper()
            asset = Asset(
                asset_id=f"{asset_prefix}{2000 + idx}",
                asset_type=asset_type,
                employee_id=emp_id,
                created_at=base_time + timedelta(hours=idx),
            )
            assets.append(asset)

        db.add_all(employees)
        db.add_all(assets)
        db.flush()

        engineer_specs = [
            ("ENG201", "Karthik Subramanian", "Hardware & Laptops"),
            ("ENG202", "Deepika Venkatesh", "Networking & VPN"),
            ("ENG203", "Manoj Tiwari", "OS & Enterprise Software"),
            ("ENG204", "Swati Kulkarni", "Peripherals & Printers"),
            ("ENG205", "Rajesh Khanna", "Infrastructure & Security"),
        ]
        engineers = [
            Engineer(
                engineer_id=eng_id,
                name=name,
                email=f"{eng_id.lower()}@smartfix.com",
                specialization=spec,
                password_hash=default_pw_hash,
                created_at=base_time,
            )
            for eng_id, name, spec in engineer_specs
        ]
        db.add_all(engineers)
        db.flush()

        # 50 requests: 12 Open, 8 Assigned, 10 In Progress, 15 Resolved, 5 Closed
        statuses = (
            ["Open"] * 12
            + ["Assigned"] * 8
            + ["In Progress"] * 10
            + ["Resolved"] * 15
            + ["Closed"] * 5
        )

        requests: list[ServiceRequest] = []
        for i in range(50):
            req_id = f"SR{101 + i}"
            emp = employees[i % len(employees)]
            asset = assets[i % len(assets)]
            title, desc, priority = ISSUE_TEMPLATES[i % len(ISSUE_TEMPLATES)]
            status_val = statuses[i]
            eng_id = None if status_val == "Open" else engineers[i % len(engineers)].engineer_id
            created_at = base_time + timedelta(hours=24 + i * 3)
            resolved_at = (
                created_at + timedelta(hours=6) if status_val in ("Resolved", "Closed") else None
            )
            resolution_notes = (
                "Root cause identified and issue resolved per SOP."
                if status_val in ("Resolved", "Closed")
                else None
            )

            sr = ServiceRequest(
                request_id=req_id,
                employee_id=emp.employee_id,
                asset_id=asset.asset_id,
                engineer_id=eng_id,
                title=title,
                description=desc,
                priority=priority,
                status=status_val,
                resolution_notes=resolution_notes,
                created_at=created_at,
                resolved_at=resolved_at,
            )
            requests.append(sr)

        db.add_all(requests)
        db.flush()

        comments: list[Comment] = []
        for i in range(35):
            sr = requests[i + 12]  # Assigned / In Progress / Resolved / Closed requests
            eng = engineers[i % len(engineers)]
            comments.append(
                Comment(
                    request_id=sr.request_id,
                    author_id=eng.engineer_id,
                    author_name=eng.name,
                    author_role="Engineer",
                    comment=f"Initial diagnostics completed for {sr.request_id}.",
                    created_at=sr.created_at + timedelta(hours=1),
                )
            )
        db.add_all(comments)
        db.commit()
        print("Seeded 20 employees, 5 engineers, 20 assets, 50 requests, and 35 comments.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
