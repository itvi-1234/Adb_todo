from abc import ABC, abstractmethod

from pymongo import ASCENDING


class TodoRepository(ABC):
    """Where TODOs are stored. Views only know this interface, not the database."""

    @abstractmethod
    def all(self) -> list[dict]: ...

    @abstractmethod
    def add(self, description: str) -> dict: ...


class MongoTodoRepository(TodoRepository):
    def __init__(self, collection):
        self._collection = collection

    def all(self):
        # _id always has an index and starts with the creation time, so this is oldest first.
        docs = self._collection.find({}, {"description": 1}).sort("_id", ASCENDING)
        return [self._to_json(doc) for doc in docs]

    def add(self, description):
        doc = {"description": description}
        self._collection.insert_one(doc)
        return self._to_json(doc)

    @staticmethod
    def _to_json(doc):
        return {"id": str(doc["_id"]), "description": doc["description"]}
