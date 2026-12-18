import pytest
from app import app

@pytest.fixture
def client(tmp_path):
    app.config.update(TESTING=True, DATABASE=str(tmp_path / "test.sqlite3"))
    with app.test_client() as c:
        yield c

def add(c, email="a@example.com"):
    return c.post("/api/employees", json={"name": "Asha", "email": email, "department": "QA", "salary": 25000})

def test_health(client):
    assert client.get("/health").json == {"status": "ok"}

def test_employee_crud(client):
    r = add(client)
    assert r.status_code == 201
    assert len(client.get("/api/employees").json) == 1
    assert client.delete("/api/employees/" + str(r.json["id"])).status_code == 204
    assert client.get("/api/employees").json == []

def test_duplicate_email(client):
    add(client)
    assert add(client).status_code == 409

def test_invalid_employee(client):
    assert client.post("/api/employees", json={"name": "", "email": "bad", "department": "QA", "salary": -1}).status_code == 400

def test_attendance_duplicate(client):
    eid = add(client).json["id"]
    data = {"employee_id": eid, "day": "2026-12-18", "status": "Present"}
    assert client.post("/api/attendance", json=data).status_code == 201
    assert client.post("/api/attendance", json=data).status_code == 409

def test_leave_workflow(client):
    eid = add(client).json["id"]
    r = client.post("/api/leaves", json={"employee_id": eid, "start_date": "2026-12-19", "end_date": "2026-12-20", "reason": "Personal"})
    assert r.status_code == 201 and r.json["status"] == "Pending"
    assert client.patch("/api/leaves/" + str(r.json["id"]), json={"status": "Approved"}).json["status"] == "Approved"

def test_invalid_leave_dates(client):
    eid = add(client).json["id"]
    assert client.post("/api/leaves", json={"employee_id": eid, "start_date": "2026-12-20", "end_date": "2026-12-19", "reason": "Personal"}).status_code == 400

def test_payroll(client):
    add(client)
    assert client.get("/api/payroll").json[0]["annual_salary"] == 300000
