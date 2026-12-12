"""Research data for the Component 2 study (proposal 3.2, FR-16): raw answers under a random study ID.

Only students who give informed consent are stored. Nothing that identifies the student is kept:
no name, email, account or Component 1 candidate ID, only a random study ID (and the answers
themselves, which the consent text asks students not to fill with identifying details).

SQLite file .data/personality_study.sqlite3 (git-ignored). One row per participant; taking the
assessment again with the same study ID replaces the earlier row, and withdrawing deletes it.
The researcher exports the rows with calibration/export_study.py; there is no web download.
"""
import json
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parents[2] / ".data" / "personality_study.sqlite3"
CONFIG_PATH = Path(__file__).parent / "config" / "study.json"


@lru_cache(maxsize=1)
def load_config(path: Path = CONFIG_PATH) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def is_open() -> bool:
    """Collection runs only after ethics approval: "open" in study.json (or PERSONALITY_STUDY_OPEN=1 for tests)."""
    return bool(load_config()["open"]) or os.getenv("PERSONALITY_STUDY_OPEN") == "1"


def database_path() -> Path:
    return Path(os.getenv("PERSONALITY_STUDY_DATABASE_PATH", DEFAULT_PATH))


@contextmanager
def connection():
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        db.execute("""CREATE TABLE IF NOT EXISTS study_responses (
            study_id TEXT PRIMARY KEY, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
            consent_version TEXT NOT NULL, record_json TEXT NOT NULL)""")
        yield db
        db.commit()
    finally:
        db.close()


def new_study_id() -> str:
    return "S-" + secrets.token_hex(6).upper()          # e.g. S-3F9A1C0B7E42: random, not derived from the student


def save(study_id: str | None, consent_version: str, record: dict) -> str:
    """Insert or replace one participant's record. Returns the study ID (a new one if none or unknown)."""
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connection() as db:
        if not study_id or not db.execute("SELECT 1 FROM study_responses WHERE study_id=?", (study_id,)).fetchone():
            study_id = new_study_id()
            db.execute("INSERT INTO study_responses VALUES (?, ?, ?, ?, ?)",
                       (study_id, now, now, consent_version, json.dumps(record)))
        else:
            db.execute("UPDATE study_responses SET updated_at=?, consent_version=?, record_json=? WHERE study_id=?",
                       (now, consent_version, json.dumps(record), study_id))
    return study_id


def withdraw(study_id: str) -> bool:
    with connection() as db:
        return db.execute("DELETE FROM study_responses WHERE study_id=?", (study_id,)).rowcount > 0


def all_records() -> list[dict]:
    with connection() as db:
        rows = db.execute("SELECT * FROM study_responses ORDER BY created_at").fetchall()
    return [{"study_id": r["study_id"], "created_at": r["created_at"], "updated_at": r["updated_at"],
             "consent_version": r["consent_version"], **json.loads(r["record_json"])} for r in rows]
