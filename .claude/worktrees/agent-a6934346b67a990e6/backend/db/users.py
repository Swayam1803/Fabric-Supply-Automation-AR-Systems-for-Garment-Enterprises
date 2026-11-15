from pymongo.database import Database

from backend.db.auth import hash_password, verify_password


def create_user(db: Database, email: str, password: str) -> str:
    if db.users.find_one({"email": email}):
        raise ValueError("email already registered")
    result = db.users.insert_one({"email": email, "password_hash": hash_password(password)})
    return str(result.inserted_id)


def verify_login(db: Database, email: str, password: str) -> str | None:
    user = db.users.find_one({"email": email})
    if user is None or not verify_password(password, user["password_hash"]):
        return None
    return str(user["_id"])
