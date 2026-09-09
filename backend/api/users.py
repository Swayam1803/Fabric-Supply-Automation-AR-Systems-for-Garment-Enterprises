from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from pymongo.database import Database

from backend.core.config import settings
from backend.db.auth import sign_user_id, verify_token
from backend.db.client import get_database
from backend.db.garments import list_garments, seed_garment_catalog
from backend.db.measurements import get_measurements, save_measurement
from backend.db.sessions import save_fitting_session
from backend.db.users import create_user, verify_login

router = APIRouter()


def require_user(user_id: str, authorization: str | None = Header(default=None)) -> str:
    """Enforces that the caller's login token matches the {user_id} in the path.

    Without this, any client could pass any user_id and read/write someone
    else's data -- login alone (returning an id) isn't an authorization check.
    """
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(401, "missing bearer token")
    token_user_id = verify_token(authorization.removeprefix("Bearer "), settings.secret_key)
    if token_user_id is None or token_user_id != user_id:
        raise HTTPException(403, "not authorized for this user")
    return user_id


class Credentials(BaseModel):
    email: str
    password: str


class MeasurementIn(BaseModel):
    chest_cm: float
    waist_cm: float | None = None
    hip_cm: float | None = None
    fabric_type: str | None = None


class FittingSessionIn(BaseModel):
    garment_id: str


@router.post("/users/register")
def register(credentials: Credentials, db: Database = Depends(get_database)) -> dict:
    try:
        user_id = create_user(db, credentials.email, credentials.password)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
    return {"user_id": user_id}


@router.post("/users/login")
def login(credentials: Credentials, db: Database = Depends(get_database)) -> dict:
    user_id = verify_login(db, credentials.email, credentials.password)
    if user_id is None:
        raise HTTPException(401, "invalid email or password")
    return {"user_id": user_id, "token": sign_user_id(user_id, settings.secret_key)}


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
