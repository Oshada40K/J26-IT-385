"""Stores each candidate's latest personality result so Component 03 can use the student's own profile.

SQLite file .data/personality.sqlite3 (the same local fallback the other modules use). One row per
candidate (the Component 1 candidate ID from the CV upload); a new assessment replaces the old one.
"""
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parents[2] / ".data" / "personality.sqlite3"


def database_path():
    return Path(os.getenv("PERSONALITY_DATABASE_PATH", DEFAULT_PATH))


@contextmanager
def connection():
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        db.execute("""CREATE TABLE IF NOT EXISTS personality_profiles (
            candidate_id TEXT PRIMARY KEY, created_at TEXT NOT NULL, profile_json TEXT NOT NULL)""")
        yield db
        db.commit()
    finally:
        db.close()


def save(candidate_id, profile):
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connection() as db:
        db.execute("""INSERT INTO personality_profiles VALUES (?, ?, ?)
                      ON CONFLICT(candidate_id) DO UPDATE SET created_at=excluded.created_at, profile_json=excluded.profile_json""",
                   (candidate_id, created, json.dumps(profile)))
    return created


def load(candidate_id):
    with connection() as db:
        row = db.execute("SELECT created_at, profile_json FROM personality_profiles WHERE candidate_id=?", (candidate_id,)).fetchone()
    return {**json.loads(row["profile_json"]), "saved_at": row["created_at"]} if row else None
