from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import hash_password
from app.database import Base, get_db
from app.main import app
from app.models import Employee, Engineer

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

ENG_HASH = hash_password("Engineer@2026")
EMP_HASH = hash_password("Rahul@2026")


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    # Provision a default Support Engineer and a second Employee for RBAC tests
    eng = Engineer(
        engineer_id="ENG201",
        name="Karthik Subramanian",
        email="eng201@smartfix.com",
        specialization="Hardware & Laptops",
        password_hash=ENG_HASH,
    )
    emp_other = Employee(
        employee_id="EMP101",
        name="Rahul Sharma",
        email="rahul@smartfix.com",
        department="Software Development",
        password_hash=EMP_HASH,
    )
    db.add_all([eng, emp_other])
    db.commit()

    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
