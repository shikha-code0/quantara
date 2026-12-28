"""
MongoDB Atlas connection manager for QUANTARA.

Uses a single shared PyMongo MongoClient with connection pooling and provides
the FastAPI `get_db()` dependency returning the `quantara` Database instance.
"""

from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.database import Database

from app.config import settings

_client: MongoClient | None = None


def get_client() -> MongoClient:
    """Return the singleton MongoClient, creating it if needed."""
    global _client
    if _client is None:
        uri = (settings.MONGODB_URI or "").strip()
        if not uri:
            raise RuntimeError("MONGODB_URI is not configured in backend/.env")
        _client = MongoClient(uri, serverSelectionTimeoutMS=10000)
    return _client


def get_database() -> Database:
    """Return the configured MongoDB database."""
    return get_client()[settings.MONGODB_DB_NAME]


def init_mongo() -> Database:
    """Verify Atlas connectivity and ensure indexes exist on startup."""
    client = get_client()
    client.admin.command("ping")
    db = client[settings.MONGODB_DB_NAME]
    db.simulation_runs.create_index([("created_at", DESCENDING)])
    db.simulation_runs.create_index([("status", ASCENDING)])
    db.arena_comparisons.create_index([("created_at", DESCENDING)])
    db.adaptive_recommendations.create_index([("created_at", DESCENDING)])
    db.evaluation_reports.create_index([("created_at", DESCENDING)])
    db.evaluation_reports.create_index([("run_id", ASCENDING)])
    return db


def close_mongo() -> None:
    """Close the MongoClient cleanly on application shutdown."""
    global _client
    if _client is not None:
        _client.close()
        _client = None


def get_db() -> Database:
    """FastAPI dependency returning the MongoDB Database object."""
    return get_database()
