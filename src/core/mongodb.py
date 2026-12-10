from pymongo import MongoClient
from pymongo.collection import Collection
from src.core.logger import getLogger
from src.config import settings


_logger = getLogger("mongodb")
class MongoDBClient:
    def __init__(self) -> None:
        self._client: MongoClient | None = None

    def connect(self) -> "MongoDBClient":
        self._client = MongoClient(settings.MONGO_URI)
        self._client.admin.command("ping")
        _logger.info("Connected to MongoDB at %s", settings.MONGO_URI)
        return self

    def __enter__(self) -> "MongoDBClient":
        return self.connect()

    def __exit__(self, *_) -> None:
        self.close()

    def get_collection(self, db_name: str, collection_name: str) -> Collection:
        if self._client is None:
            raise RuntimeError("Not connected")
        return self._client[db_name][collection_name]

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None
            _logger.info("MongoDB connection closed")
