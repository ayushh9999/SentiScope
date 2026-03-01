"""
MongoDB Data-Access Layer
Handles connection management and CRUD operations for analyses.
"""

from datetime import datetime, timezone
from pymongo import MongoClient, DESCENDING
from pymongo.errors import ConnectionFailure
from bson import ObjectId
from config import Config


class Database:
    """Thin wrapper around PyMongo for the sentiment_analyzer database."""

    _client = None
    _db = None

    @classmethod
    def connect(cls):
        """Establish (or reuse) a MongoDB connection."""
        if cls._client is None:
            try:
                cls._client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000)
                cls._client.admin.command("ping")
                cls._db = cls._client[Config.MONGO_DB]
                print(f"[Database] Connected to MongoDB – {Config.MONGO_DB}")
            except ConnectionFailure as exc:
                print(f"[Database] MongoDB connection failed: {exc}")
                cls._client = None
                cls._db = None
        return cls._db

    @classmethod
    def get_db(cls):
        if cls._db is None:
            cls.connect()
        return cls._db

    # ------------------------------------------------------------------ #
    #  Analyses collection                                                #
    # ------------------------------------------------------------------ #
    @classmethod
    def save_analysis(cls, text: str, result: dict, source: str = "manual") -> str:
        """Persist a single analysis result. Returns inserted _id as string."""
        db = cls.get_db()
        if db is None:
            return None

        doc = {
            "text": text,
            "label": result["label"],
            "score": result["score"],
            "scores": result["scores"],
            "source": source,
            "created_at": datetime.now(timezone.utc),
        }
        inserted = db.analyses.insert_one(doc)
        return str(inserted.inserted_id)

    @classmethod
    def save_batch(cls, items: list[dict]) -> list[str]:
        """Persist many analysis results at once."""
        db = cls.get_db()
        if db is None:
            return []

        docs = []
        for item in items:
            docs.append(
                {
                    "text": item["text"],
                    "label": item["result"]["label"],
                    "score": item["result"]["score"],
                    "scores": item["result"]["scores"],
                    "source": item.get("source", "batch"),
                    "created_at": datetime.now(timezone.utc),
                }
            )
        result = db.analyses.insert_many(docs)
        return [str(oid) for oid in result.inserted_ids]

    @classmethod
    def get_all_analyses(cls, limit: int = 100) -> list[dict]:
        """Return the most recent analyses."""
        db = cls.get_db()
        if db is None:
            return []

        cursor = db.analyses.find().sort("created_at", DESCENDING).limit(limit)
        results = []
        for doc in cursor:
            doc["_id"] = str(doc["_id"])
            results.append(doc)
        return results

    @classmethod
    def get_analysis_by_id(cls, analysis_id: str) -> dict | None:
        db = cls.get_db()
        if db is None:
            return None
        try:
            doc = db.analyses.find_one({"_id": ObjectId(analysis_id)})
        except Exception:
            return None
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc

    @classmethod
    def get_sentiment_stats(cls) -> dict:
        """Aggregate sentiment counts and average scores."""
        db = cls.get_db()
        if db is None:
            return {"total": 0, "positive": 0, "negative": 0, "neutral": 0}

        pipeline_agg = [
            {
                "$group": {
                    "_id": "$label",
                    "count": {"$sum": 1},
                    "avg_score": {"$avg": "$score"},
                }
            }
        ]
        agg = list(db.analyses.aggregate(pipeline_agg))
        stats = {"total": 0, "positive": 0, "negative": 0, "neutral": 0,
                 "avg_positive": 0, "avg_negative": 0, "avg_neutral": 0}
        for item in agg:
            lbl = item["_id"].lower()
            stats[lbl] = item["count"]
            stats[f"avg_{lbl}"] = round(item["avg_score"], 4)
            stats["total"] += item["count"]
        return stats

    @classmethod
    def delete_analysis(cls, analysis_id: str) -> bool:
        db = cls.get_db()
        if db is None:
            return False
        try:
            result = db.analyses.delete_one({"_id": ObjectId(analysis_id)})
            return result.deleted_count > 0
        except Exception:
            return False

    @classmethod
    def clear_all(cls) -> int:
        """Delete every document – mainly for development/reset."""
        db = cls.get_db()
        if db is None:
            return 0
        result = db.analyses.delete_many({})
        return result.deleted_count
