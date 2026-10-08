import pytest

from backend.db.users import create_user, ensure_admin_seeded, get_user_by_id, list_users, verify_login


def test_create_user_then_login_succeeds(fake_db):
    user_id = create_user(fake_db, "Alice", "a@example.com", "hunter2")

    assert verify_login(fake_db, "a@example.com", "hunter2") == user_id


def test_login_fails_with_wrong_password(fake_db):
    create_user(fake_db, "Alice", "a@example.com", "hunter2")

    assert verify_login(fake_db, "a@example.com", "wrong") is None


def test_login_fails_for_unknown_email(fake_db):
    assert verify_login(fake_db, "nobody@example.com", "hunter2") is None


def test_duplicate_email_raises(fake_db):
    create_user(fake_db, "Alice", "a@example.com", "hunter2")

    with pytest.raises(ValueError):
        create_user(fake_db, "Alice", "a@example.com", "other-password")


def test_password_hash_not_stored_plaintext(fake_db):
    create_user(fake_db, "Alice", "a@example.com", "hunter2")

    stored = fake_db.users.find_one({"email": "a@example.com"})
    assert stored["password_hash"] != "hunter2"


def test_new_user_defaults_to_user_role_with_created_at(fake_db):
    create_user(fake_db, "Alice", "a@example.com", "hunter2")

    stored = fake_db.users.find_one({"email": "a@example.com"})
    assert stored["role"] == "user"
    assert stored["created_at"] is not None


def test_get_user_by_id_returns_none_for_unknown_id(fake_db):
    assert get_user_by_id(fake_db, "000000000000000000000000") is None


def test_get_user_by_id_returns_none_for_malformed_id(fake_db):
    assert get_user_by_id(fake_db, "not-an-object-id") is None


def test_get_user_by_id_returns_the_matching_user(fake_db):
    user_id = create_user(fake_db, "Alice", "a@example.com", "hunter2")

    assert get_user_by_id(fake_db, user_id)["email"] == "a@example.com"


def test_list_users_returns_every_user(fake_db):
    create_user(fake_db, "Alice", "a@example.com", "hunter2")
    create_user(fake_db, "Bob", "b@example.com", "hunter2")

    assert {u["email"] for u in list_users(fake_db)} == {"a@example.com", "b@example.com"}


def test_ensure_admin_seeded_creates_admin_role(fake_db):
    ensure_admin_seeded(fake_db, "admin@example.com", "adminpass1")

    stored = fake_db.users.find_one({"email": "admin@example.com"})
    assert stored["role"] == "admin"


def test_ensure_admin_seeded_is_idempotent(fake_db):
    ensure_admin_seeded(fake_db, "admin@example.com", "adminpass1")
    ensure_admin_seeded(fake_db, "admin@example.com", "adminpass1")

    assert len(list_users(fake_db)) == 1


def test_ensure_admin_seeded_noops_when_unconfigured(fake_db):
    ensure_admin_seeded(fake_db, "", "")

    assert list_users(fake_db) == []
