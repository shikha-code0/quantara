"""
MongoDB document helpers for QUANTARA collections.

Collections in MongoDB (`quantara` database):
- simulation_runs: Stores each simulation run with embedded `events` and `chaos_events`.
- arena_comparisons: Stores paired Baseline vs Recovery-Enabled benchmarks.
- adaptive_recommendations: Stores rule-based follow-up test scenarios.
- evaluation_reports: Stores generated JSON + Markdown evaluation reports.
"""

from datetime import datetime, timezone
from typing import Any, Dict


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def ensure_iso(value: Any) -> str:
    """Convert a datetime or ISO string to an ISO-8601 string."""
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.isoformat()
    return str(value) if value is not None else ""


def strip_mongo_id(doc: Dict[str, Any] | None) -> Dict[str, Any] | None:
    """Return a shallow copy of a MongoDB document without internal `_id`."""
    if doc is None:
        return None
    out = dict(doc)
    out.pop("_id", None)
    return out
