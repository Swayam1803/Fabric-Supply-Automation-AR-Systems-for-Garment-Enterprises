from datetime import datetime, timezone

from pymongo.database import Database


def save_fitting_session(db: Database, user_id: str, garment_id: str) -> str:
    doc = {"user_id": user_id, "garment_id": garment_id, "created_at": datetime.now(timezone.utc)}
    result = db.fitting_sessions.insert_one(doc)
    return str(result.inserted_id)
