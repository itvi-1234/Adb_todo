"""MongoDB connection, created once and shared by the whole app."""
import os

from pymongo import MongoClient

MONGO_URI = "mongodb://{host}:{port}".format(
    host=os.environ.get("MONGO_HOST", "localhost"),
    port=os.environ.get("MONGO_PORT", "27017"),
)
DATABASE_NAME = "test_db"

# MongoClient keeps its own connection pool and is safe to share between requests.
# serverSelectionTimeoutMS: if Mongo is down, fail after 5 seconds instead of the default 30.
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client[DATABASE_NAME]
