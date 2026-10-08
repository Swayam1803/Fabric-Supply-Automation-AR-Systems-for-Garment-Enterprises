from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from pymongo.database import Database

from backend.db.auth import hash_password, verify_password


def create_user(db: Database, name: str, email: str, password: str, role: str = "user") -> str:
    if db.users.find_one({"email": email}):
        raise ValueError("email already registered")
    result = db.users.insert_one({
        "name": name,
        "email": email,
        "password_hash": hash_password(password),
        "role": role,
        "created_at": datetime.now(timezone.utc),
    })
    return str(result.inserted_id)


def verify_login(db: Database, email: str, password: str) -> str | None:
    user = db.users.find_one({"email": email})
    if user is None or not verify_password(password, user["password_hash"]):
        return None
    return str(user["_id"])


def get_user_by_id(db: Database, user_id: str) -> dict | None:
    try:
        object_id = ObjectId(user_id)
    except InvalidId:
        return None
    return db.users.find_one({"_id": object_id})


def list_users(db: Database) -> list[dict]:
    return list(db.users.find({}))


def ensure_admin_seeded(db: Database, email: str, password: str) -> None:
    """Idempotently creates one admin user from env-configured credentials.

    No-ops if email/password aren't configured (e.g. a fresh checkout with no
    .env yet) or if that email is already registered -- safe to call on
    every startup.
    """
    if not email or not password or db.users.find_one({"email": email}):
        return
    create_user(db, "Admin", email, password, role="admin")
