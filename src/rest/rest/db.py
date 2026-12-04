from django.conf import settings
from pymongo import MongoClient

# One client for the whole app: it keeps its own connection pool.
# Give up after 5s when Mongo is down, instead of the default 30s.
client = MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=5000)
db = client[settings.MONGO_DB]
