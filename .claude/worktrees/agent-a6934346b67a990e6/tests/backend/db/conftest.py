import pytest
from bson import ObjectId


class FakeCollection:
    def __init__(self):
        self.docs: list[dict] = []

    @staticmethod
    def _matches(doc: dict, query: dict) -> bool:
        return all(doc.get(key) == value for key, value in query.items())

    def find_one(self, query: dict) -> dict | None:
        for doc in self.docs:
            if self._matches(doc, query):
                return doc
        return None

    def find(self, query: dict | None = None) -> list[dict]:
        return [doc for doc in self.docs if self._matches(doc, query or {})]

    def count_documents(self, query: dict) -> int:
        return len(self.find(query))

    def insert_one(self, doc: dict):
        doc = {**doc, "_id": ObjectId()}
        self.docs.append(doc)
        return type("Result", (), {"inserted_id": doc["_id"]})()

    def insert_many(self, docs: list[dict]) -> None:
        for doc in docs:
            self.insert_one(doc)

    def update_one(self, query: dict, update: dict, upsert: bool = False):
        doc = self.find_one(query)
        if doc is not None:
            doc.update(update["$set"])
        elif upsert:
            self.insert_one({**query, **update["$set"]})

    def delete_one(self, query: dict) -> None:
        doc = self.find_one(query)
        if doc is not None:
            self.docs.remove(doc)


class FakeDatabase:
    def __init__(self):
        self._collections: dict[str, FakeCollection] = {}

    def __getattr__(self, name: str) -> FakeCollection:
        return self._collections.setdefault(name, FakeCollection())


@pytest.fixture
def fake_db() -> FakeDatabase:
    return FakeDatabase()
