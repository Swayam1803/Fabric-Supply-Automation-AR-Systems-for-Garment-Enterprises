from datetime import datetime, timezone

from pymongo.database import Database


def save_measurement(db: Database, user_id: str, measurement: dict) -> str:
    doc = {**measurement, "user_id": user_id, "created_at": datetime.now(timezone.utc)}
    result = db.measurements_history.insert_one(doc)
    return str(result.inserted_id)


def get_measurements(db: Database, user_id: str) -> list[dict]:
    docs = db.measurements_history.find({"user_id": user_id})
    return [{**doc, "_id": str(doc["_id"])} for doc in docs]
