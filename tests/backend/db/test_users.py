import pytest

from backend.db.users import create_user, verify_login


def test_create_user_then_login_succeeds(fake_db):
    user_id = create_user(fake_db, "a@example.com", "hunter2")

    assert verify_login(fake_db, "a@example.com", "hunter2") == user_id


def test_login_fails_with_wrong_password(fake_db):
    create_user(fake_db, "a@example.com", "hunter2")

    assert verify_login(fake_db, "a@example.com", "wrong") is None


def test_login_fails_for_unknown_email(fake_db):
    assert verify_login(fake_db, "nobody@example.com", "hunter2") is None


def test_duplicate_email_raises(fake_db):
    create_user(fake_db, "a@example.com", "hunter2")

    with pytest.raises(ValueError):
        create_user(fake_db, "a@example.com", "other-password")


def test_password_hash_not_stored_plaintext(fake_db):
    create_user(fake_db, "a@example.com", "hunter2")

    stored = fake_db.users.find_one({"email": "a@example.com"})
    assert stored["password_hash"] != "hunter2"
