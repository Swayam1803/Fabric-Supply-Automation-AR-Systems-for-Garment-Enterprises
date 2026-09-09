from pymongo import MongoClient
from pymongo.database import Database

from backend.core.config import settings

_client: MongoClient | None = None


def get_database() -> Database:
    global _client
    if _client is None:
        _client = MongoClient(settings.mongo_uri)
    return _client[settings.mongo_db_name]
