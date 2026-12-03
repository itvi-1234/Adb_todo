"""Database layer for TODOs: every MongoDB query for todos lives here."""
from datetime import datetime, timezone


class TodoRepository:
    """Reads and writes TODO items in a MongoDB collection."""

    def __init__(self, collection):
        self.collection = collection

    def list_all(self):
        """Return all TODOs, oldest first."""
        documents = self.collection.find().sort("created_at", 1)
        return [self._to_dict(document) for document in documents]

    def create(self, description):
        """Save a new TODO and return it."""
        document = {
            "description": description,
            "created_at": datetime.now(timezone.utc),
        }
        result = self.collection.insert_one(document)
        document["_id"] = result.inserted_id
        return self._to_dict(document)

    @staticmethod
    def _to_dict(document):
        """Turn a Mongo document into JSON-friendly data (ObjectId is not JSON)."""
        return {
            "id": str(document["_id"]),
            "description": document.get("description", ""),
        }
