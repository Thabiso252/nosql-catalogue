"""MongoDB connection helpers."""

import os

from pymongo import MongoClient
from pymongo.database import Database

DEFAULT_URI = "mongodb://localhost:27017"
DEFAULT_DB_NAME = "catalogue"


def get_client(uri: str | None = None) -> MongoClient:
    """Create a client that fails quickly when MongoDB is unreachable."""
    return MongoClient(
        uri or os.getenv("MONGO_URI", DEFAULT_URI),
        serverSelectionTimeoutMS=3000,
    )


def get_db(name: str | None = None, uri: str | None = None) -> Database:
    """Return the catalogue database handle."""
    return get_client(uri)[name or os.getenv("MONGO_DB", DEFAULT_DB_NAME)]
