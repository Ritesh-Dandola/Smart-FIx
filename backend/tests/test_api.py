from fastapi.testclient import TestClient


def _register_and_login_employee(
    client: TestClient,
    employee_id: str = "EMP107",
    email: str = "anil@example.com",
    password: str = "Anil@2026",
) -> str:
    client.post(
        "/auth/register",
        json={
            "employee_id": employee_id,
            "name": "Anil Kumar",
            "email": email,
            "department": "Finance",
            "password": password,
        },
    )
    res = client.post("/auth/login", json={"email": email, "password": password})
    return res.json()["access_token"]


def _login_engineer(client: TestClient) -> str:
    res = client.post(
        "/auth/login",
        json={"email": "eng201@smartfix.com", "password": "Engineer@2026"},
    )
    return res.json()["access_token"]


def test_tc01_register_valid_employee(client: TestClient) -> None:
    res = client.post(
        "/auth/register",
        json={
            "employee_id": "EMP107",
            "name": "Anil Kumar",
            "email": "anil@example.com",
            "department": "Finance",
            "password": "Anil@2026",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["employee_id"] == "EMP107"
    assert data["role"] == "Employee"


def test_tc02_register_duplicate_email(client: TestClient) -> None:
    payload = {
        "employee_id": "EMP107",
        "name": "Anil Kumar",
        "email": "anil@example.com",
        "department": "Finance",
        "password": "Anil@2026",
    }
    assert client.post("/auth/register", json=payload).status_code == 201
    dup = client.post("/auth/register", json={**payload, "employee_id": "EMP108"})
    assert dup.status_code == 409


def test_tc03_login_valid_credentials(client: TestClient) -> None:
    _register_and_login_employee(client)
    res = client.post("/auth/login", json={"email": "anil@example.com", "password": "Anil@2026"})
    assert res.status_code == 200
    data = res.json()
    assert data["token_type"] == "Bearer"
    assert data["role"] == "Employee"
    assert "access_token" in data


def test_tc04_login_invalid_password(client: TestClient) -> None:
    _register_and_login_employee(client)
    res = client.post(
        "/auth/login",
        json={"email": "anil@example.com", "password": "WrongPassword"},
    )
    assert res.status_code == 401


def test_tc05_create_valid_request(client: TestClient) -> None:
    token = _register_and_login_employee(client)
    res = client.post(
        "/requests",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "asset_type": "Laptop",
            "asset_id": "LAP2045",
            "title": "Laptop overheating",
            "description": "Laptop shuts down automatically after 20 minutes of usage.",
            "priority": "High",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["request_id"].startswith("SR")
    assert data["status"] == "Open"
    assert data["priority"] == "High"


def test_tc06_create_request_without_title(client: TestClient) -> None:
    token = _register_and_login_employee(client)
    res = client.post(
        "/requests",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "asset_type": "Laptop",
            "asset_id": "LAP2045",
            "title": "PC",
            "description": "Short",
            "priority": "High",
        },
    )
    assert res.status_code == 422


def test_tc07_retrieve_existing_request(client: TestClient) -> None:
    token = _register_and_login_employee(client)
    created = client.post(
        "/requests",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "asset_type": "Laptop",
            "asset_id": "LAP2045",
            "title": "Laptop overheating",
            "description": "Laptop shuts down automatically after 20 minutes of usage.",
            "priority": "High",
        },
    ).json()
    res = client.get(
        f"/requests/{created['request_id']}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["title"] == "Laptop overheating"


def test_tc08_retrieve_non_existing_request(client: TestClient) -> None:
    token = _register_and_login_employee(client)
    res = client.get("/requests/SR999", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 404


def test_tc09_assign_request_using_employee_account(client: TestClient) -> None:
    token = _register_and_login_employee(client)
    created = client.post(
        "/requests",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "asset_type": "Laptop",
            "asset_id": "LAP2045",
            "title": "Laptop overheating",
            "description": "Laptop shuts down automatically after 20 minutes of usage.",
            "priority": "High",
        },
    ).json()
    res = client.patch(
        f"/requests/{created['request_id']}/assign",
        headers={"Authorization": f"Bearer {token}"},
        json={"engineer_id": "ENG201"},
    )
    assert res.status_code == 403


def test_tc10_access_protected_api_without_token(client: TestClient) -> None:
    res = client.get("/requests")
    assert res.status_code == 401


def test_tc11_access_another_employees_request(client: TestClient) -> None:
    token_rahul = client.post(
        "/auth/login", json={"email": "rahul@smartfix.com", "password": "Rahul@2026"}
    ).json()["access_token"]
    rahul_req = client.post(
        "/requests",
        headers={"Authorization": f"Bearer {token_rahul}"},
        json={
            "asset_type": "Laptop",
            "asset_id": "LAP1001",
            "title": "Laptop not starting",
            "description": "Laptop fails to boot past BIOS screen.",
            "priority": "High",
        },
    ).json()

    token_anil = _register_and_login_employee(client)
    res = client.get(
        f"/requests/{rahul_req['request_id']}",
        headers={"Authorization": f"Bearer {token_anil}"},
    )
    assert res.status_code == 403


def test_tc12_tc13_engineer_lifecycle_and_invalid_transition(client: TestClient) -> None:
    emp_token = _register_and_login_employee(client)
    created = client.post(
        "/requests",
        headers={"Authorization": f"Bearer {emp_token}"},
        json={
            "asset_type": "Laptop",
            "asset_id": "LAP2045",
            "title": "Laptop overheating",
            "description": "Laptop shuts down automatically after 20 minutes of usage.",
            "priority": "High",
        },
    ).json()
    req_id = created["request_id"]
    eng_token = _login_engineer(client)

    # TC13: Invalid status transition Open -> Closed must fail with 409 Conflict
    invalid = client.patch(
        f"/requests/{req_id}/status",
        headers={"Authorization": f"Bearer {eng_token}"},
        json={"status": "Closed"},
    )
    assert invalid.status_code == 409

    # TC12: Assign -> In Progress -> Resolved -> Closed
    assigned = client.patch(
        f"/requests/{req_id}/assign",
        headers={"Authorization": f"Bearer {eng_token}"},
        json={"engineer_id": "ENG201"},
    )
    assert assigned.status_code == 200
    assert assigned.json()["status"] == "Assigned"

    in_prog = client.patch(
        f"/requests/{req_id}/status",
        headers={"Authorization": f"Bearer {eng_token}"},
        json={"status": "In Progress"},
    )
    assert in_prog.status_code == 200
    assert in_prog.json()["status"] == "In Progress"

    comment_res = client.post(
        f"/requests/{req_id}/comments",
        headers={"Authorization": f"Bearer {eng_token}"},
        json={"comment": "Cooling fan replaced successfully."},
    )
    assert comment_res.status_code == 201

    resolved = client.patch(
        f"/requests/{req_id}/status",
        headers={"Authorization": f"Bearer {eng_token}"},
        json={"status": "Resolved", "resolution_notes": "Fan replaced"},
    )
    assert resolved.status_code == 200
    assert resolved.json()["resolved_at"] is not None


def test_tc14_delete_open_request_using_engineer_account(client: TestClient) -> None:
    emp_token = _register_and_login_employee(client)
    created = client.post(
        "/requests",
        headers={"Authorization": f"Bearer {emp_token}"},
        json={
            "asset_type": "Printer",
            "asset_id": "PRI3001",
            "title": "Paper jam error",
            "description": "Printer tray 2 jams continuously on every job.",
            "priority": "Low",
        },
    ).json()
    eng_token = _login_engineer(client)
    res = client.delete(
        f"/requests/{created['request_id']}",
        headers={"Authorization": f"Bearer {eng_token}"},
    )
    assert res.status_code == 204


def test_tc15_retrieve_paginated_requests_and_health(client: TestClient) -> None:
    emp_token = _register_and_login_employee(client)
    for i in range(6):
        client.post(
            "/requests",
            headers={"Authorization": f"Bearer {emp_token}"},
            json={
                "asset_type": "Laptop",
                "asset_id": f"LAP20{i}",
                "title": f"Hardware issue number {i}",
                "description": "Detailed description for automated pagination test.",
                "priority": "Medium",
            },
        )

    res = client.get(
        "/requests?page=2&limit=2&sort_by=created_at&order=asc",
        headers={"Authorization": f"Bearer {emp_token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 6
    assert data["page"] == 2
    assert data["limit"] == 2
    assert data["total_pages"] == 3
    assert len(data["items"]) == 2

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "Healthy"
    assert health.json()["database"] == "Connected"
