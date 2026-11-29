from django.conf import settings
from pymongo import MongoClient

_client = MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=5000)
_db = _client[settings.MONGO_DB_NAME]

panels = _db["sample_panels"]
samples = _db["samples"]

