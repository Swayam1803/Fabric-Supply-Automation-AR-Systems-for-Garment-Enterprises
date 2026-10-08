import pytest
from fastapi.testclient import TestClient

from backend.db.client import get_database
from backend.db.garments import _SEED_GARMENTS
from backend.main import app
from tests.backend.db.conftest import FakeDatabase


@pytest.fixture
def client():
    fake_db = FakeDatabase()
    app.dependency_overrides[get_database] = lambda: fake_db
    yield TestClient(app)
    app.dependency_overrides.pop(get_database, None)


def register(client, name="Alice", email="a@example.com", password="hunter22", confirm=None):
    return client.post(
        "/users/register",
        json={"name": name, "email": email, "password": password, "confirm_password": confirm or password},
    )


def test_register_then_login_then_save_and_list_measurement(client):
    reg = register(client)
    assert reg.status_code == 200
    user_id = reg.json()["user_id"]

    login = client.post("/users/login", json={"email": "a@example.com", "password": "hunter22"})
    assert login.status_code == 200
    assert login.json()["user_id"] == user_id
    assert login.json()["name"] == "Alice"
    assert login.json()["role"] == "user"
    headers = {"Authorization": f"Bearer {login.json()['token']}"}

    save = client.post(f"/users/{user_id}/measurements", json={"chest_cm": 100.0}, headers=headers)
    assert save.status_code == 200

    listed = client.get(f"/users/{user_id}/measurements", headers=headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["chest_cm"] == 100.0


def test_register_response_never_includes_password(client):
    reg = register(client)

    assert "password" not in reg.text and "password_hash" not in reg.text


def test_register_rejects_invalid_email(client):
    response = register(client, email="not-an-email")

    assert response.status_code == 422


def test_register_rejects_short_password(client):
    response = register(client, password="short", confirm="short")

    assert response.status_code == 422


def test_register_rejects_mismatched_confirm_password(client):
    response = register(client, password="hunter2hunter2", confirm="different12345")

    assert response.status_code == 422


def test_measurements_reject_missing_token(client):
    user_id = register(client).json()["user_id"]

    response = client.get(f"/users/{user_id}/measurements")

    assert response.status_code == 401


def test_measurements_reject_another_users_token(client):
    user_a = register(client, name="Alice", email="a@example.com").json()["user_id"]
    register(client, name="Bob", email="b@example.com")
    login_b = client.post("/users/login", json={"email": "b@example.com", "password": "hunter22"})
    headers_b = {"Authorization": f"Bearer {login_b.json()['token']}"}

    response = client.get(f"/users/{user_a}/measurements", headers=headers_b)

    assert response.status_code == 403


def test_login_with_wrong_password_returns_401(client):
    register(client)

    response = client.post("/users/login", json={"email": "a@example.com", "password": "wrong"})

    assert response.status_code == 401


def test_duplicate_registration_returns_409(client):
    register(client)

    response = register(client, password="other12345", confirm="other12345")

    assert response.status_code == 409


def test_garments_endpoint_seeds_and_lists(client):
    response = client.get("/garments")

    assert response.status_code == 200
    assert len(response.json()) == len(_SEED_GARMENTS)


def _login_headers(client, email, password="hunter22"):
    login = client.post("/users/login", json={"email": email, "password": password})
    return {"Authorization": f"Bearer {login.json()['token']}"}


def test_admin_users_rejects_missing_token(client):
    response = client.get("/admin/users")

    assert response.status_code == 401


def test_admin_users_rejects_normal_user(client):
    register(client, name="Alice", email="a@example.com")
    headers = _login_headers(client, "a@example.com")

    response = client.get("/admin/users", headers=headers)

    assert response.status_code == 403


def test_admin_users_allows_admin_and_hides_password_hash(client):
    from backend.db.client import get_database as get_database_dep
    from backend.db.users import ensure_admin_seeded

    ensure_admin_seeded(app.dependency_overrides[get_database_dep](), "admin@example.com", "adminpass1")
    register(client, name="Alice", email="a@example.com")
    headers = _login_headers(client, "admin@example.com", "adminpass1")

    response = client.get("/admin/users", headers=headers)

    assert response.status_code == 200
    emails = {u["email"] for u in response.json()}
    assert emails == {"admin@example.com", "a@example.com"}
    assert all("password_hash" not in u for u in response.json())
