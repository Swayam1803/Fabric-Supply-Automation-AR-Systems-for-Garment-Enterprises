import re

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, field_validator, model_validator
from pymongo.database import Database

from backend.core.config import settings
from backend.db.auth import sign_user_id, verify_token
from backend.db.client import get_database
from backend.db.garments import list_garments, seed_garment_catalog
from backend.db.measurements import get_measurements, save_measurement
from backend.db.sessions import save_fitting_session
from backend.db.users import create_user, get_user_by_id, list_users, verify_login

router = APIRouter()

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _authenticated_user_id(authorization: str | None) -> str:
    """Extracts and verifies the caller's user_id from a Bearer token.

    Shared by require_user (which additionally checks the token matches a
    {user_id} path param) and require_admin (which checks the role instead).
    """
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(401, "missing bearer token")
    token_user_id = verify_token(authorization.removeprefix("Bearer "), settings.secret_key)
    if token_user_id is None:
        raise HTTPException(401, "invalid token")
    return token_user_id


def require_user(user_id: str, authorization: str | None = Header(default=None)) -> str:
    """Enforces that the caller's login token matches the {user_id} in the path.

    Without this, any client could pass any user_id and read/write someone
    else's data -- login alone (returning an id) isn't an authorization check.
    """
    token_user_id = _authenticated_user_id(authorization)
    if token_user_id != user_id:
        raise HTTPException(403, "not authorized for this user")
    return user_id


def require_admin(authorization: str | None = Header(default=None), db: Database = Depends(get_database)) -> str:
    """Enforces that the caller's token belongs to a user with role == "admin".

    Role is always re-read from the database by the token's user_id -- never
    trusted from the client (there's no role in the token or request body).
    """
    user_id = _authenticated_user_id(authorization)
    user = get_user_by_id(db, user_id)
    if user is None or user.get("role") != "admin":
        raise HTTPException(403, "admin access required")
    return user_id


def _public_user(doc: dict) -> dict:
    """Strips password_hash and normalizes a user document for API responses."""
    return {
        "id": str(doc["_id"]),
        "name": doc.get("name", ""),
        "email": doc["email"],
        "role": doc.get("role", "user"),
        "created_at": doc.get("created_at"),
    }


class Credentials(BaseModel):
    email: str
    password: str


class RegisterIn(BaseModel):
    name: str
    email: str
    password: str
    confirm_password: str

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("name is required")
        return value.strip()

    @field_validator("email")
    @classmethod
    def email_valid_format(cls, value: str) -> str:
        if not _EMAIL_RE.match(value):
            raise ValueError("invalid email format")
        return value

    @field_validator("password")
    @classmethod
    def password_min_length(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError("password must be at least 8 characters")
        return value

    @model_validator(mode="after")
    def passwords_match(self) -> "RegisterIn":
        if self.password != self.confirm_password:
            raise ValueError("password and confirm_password must match")
        return self


class MeasurementIn(BaseModel):
    chest_cm: float
    waist_cm: float | None = None
    hip_cm: float | None = None
    fabric_type: str | None = None


class FittingSessionIn(BaseModel):
    garment_id: str


@router.post("/users/register")
def register(payload: RegisterIn, db: Database = Depends(get_database)) -> dict:
    try:
        user_id = create_user(db, payload.name, payload.email, payload.password)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
    return {"user_id": user_id}


@router.post("/users/login")
def login(credentials: Credentials, db: Database = Depends(get_database)) -> dict:
    user_id = verify_login(db, credentials.email, credentials.password)
    if user_id is None:
        raise HTTPException(401, "invalid email or password")
    user = get_user_by_id(db, user_id)
    return {
        "user_id": user_id,
        "token": sign_user_id(user_id, settings.secret_key),
        "name": user.get("name", ""),
        "role": user.get("role", "user"),
    }


@router.get("/admin/users")
def admin_list_users(_: str = Depends(require_admin), db: Database = Depends(get_database)) -> list[dict]:
    return [_public_user(doc) for doc in list_users(db)]


@router.post("/users/{user_id}/measurements")
def add_measurement(
    measurement: MeasurementIn, user_id: str = Depends(require_user), db: Database = Depends(get_database)
) -> dict:
    saved_id = save_measurement(db, user_id, measurement.model_dump(exclude_none=True))
    return {"id": saved_id}


@router.get("/users/{user_id}/measurements")
def list_measurements(user_id: str = Depends(require_user), db: Database = Depends(get_database)) -> list[dict]:
    return get_measurements(db, user_id)


@router.get("/garments")
def get_garments(db: Database = Depends(get_database)) -> list[dict]:
    seed_garment_catalog(db)
    return list_garments(db)


@router.post("/users/{user_id}/fitting-sessions")
def add_fitting_session(
    session: FittingSessionIn, user_id: str = Depends(require_user), db: Database = Depends(get_database)
) -> dict:
    saved_id = save_fitting_session(db, user_id, session.garment_id)
    return {"id": saved_id}
