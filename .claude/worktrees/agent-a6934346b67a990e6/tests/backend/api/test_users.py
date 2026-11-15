import pytest
from fastapi.testclient import TestClient

from backend.db.client import get_database
from backend.main import app
from tests.backend.db.conftest import FakeDatabase


@pytest.fixture
def client():
    fake_db = FakeDatabase()
    app.dependency_overrides[get_database] = lambda: fake_db
    yield TestClient(app)
    app.dependency_overrides.pop(get_database, None)


def test_register_then_login_then_save_and_list_measurement(client):
    register = client.post("/users/register", json={"email": "a@example.com", "password": "hunter2"})
    assert register.status_code == 200
    user_id = register.json()["user_id"]

    login = client.post("/users/login", json={"email": "a@example.com", "password": "hunter2"})
    assert login.status_code == 200
    assert login.json()["user_id"] == user_id
    headers = {"Authorization": f"Bearer {login.json()['token']}"}

    save = client.post(f"/users/{user_id}/measurements", json={"chest_cm": 100.0}, headers=headers)
    assert save.status_code == 200

    listed = client.get(f"/users/{user_id}/measurements", headers=headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["chest_cm"] == 100.0


def test_measurements_reject_missing_token(client):
    register = client.post("/users/register", json={"email": "a@example.com", "password": "hunter2"})
    user_id = register.json()["user_id"]

    response = client.get(f"/users/{user_id}/measurements")

    assert response.status_code == 401


def test_measurements_reject_another_users_token(client):
    user_a = client.post("/users/register", json={"email": "a@example.com", "password": "hunter2"}).json()["user_id"]
    client.post("/users/register", json={"email": "b@example.com", "password": "hunter2"})
    login_b = client.post("/users/login", json={"email": "b@example.com", "password": "hunter2"})
    headers_b = {"Authorization": f"Bearer {login_b.json()['token']}"}

    response = client.get(f"/users/{user_a}/measurements", headers=headers_b)

    assert response.status_code == 403


def test_login_with_wrong_password_returns_401(client):
    client.post("/users/register", json={"email": "a@example.com", "password": "hunter2"})

    response = client.post("/users/login", json={"email": "a@example.com", "password": "wrong"})

    assert response.status_code == 401


def test_duplicate_registration_returns_409(client):
    client.post("/users/register", json={"email": "a@example.com", "password": "hunter2"})

    response = client.post("/users/register", json={"email": "a@example.com", "password": "other"})

    assert response.status_code == 409


def test_garments_endpoint_seeds_and_lists(client):
    response = client.get("/garments")

    assert response.status_code == 200
    assert len(response.json()) == 3
