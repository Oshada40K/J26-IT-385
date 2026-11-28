"""Research data for Component 03: "fits me / doesn't fit me" feedback and a short user study.

Saved ONLY when the signed-in user has turned on research consent on their Profile page.
Rows are keyed by a SHA-256 pseudonym of the account, never by name or email, and analysis
(`evaluation/research_report.py`) re-checks consent, so withdrawing consent removes a person's
answers from every report. Mounted under /api/auth so the session cookie reaches it.
"""
import hashlib
import time
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..auth import profile, repository

router = APIRouter(prefix="/api/auth/career-research", tags=["Explainable Career Recommendation - research"])

SECTIONS = ("why", "why_not", "dream_career", "what_if", "confidence", "market", "trust", "sandbox", "career_map")
SCHEMA = [
    """CREATE TABLE IF NOT EXISTS c3_feedback (
        participant TEXT NOT NULL, candidate_id TEXT NOT NULL, job TEXT NOT NULL,
        ranking INTEGER NOT NULL, fit_score REAL NOT NULL, verdict INTEGER NOT NULL,
        created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL,
        PRIMARY KEY (participant, candidate_id, job))""",
    """CREATE TABLE IF NOT EXISTS c3_study (
        participant TEXT NOT NULL, section TEXT NOT NULL,
        clarity INTEGER NOT NULL, trust INTEGER NOT NULL, usefulness INTEGER NOT NULL, comment TEXT,
        created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL,
        PRIMARY KEY (participant, section))""",
]


def participant(account):
    """Stable pseudonym for an account (the same rule is used by the report to re-check consent)."""
    return hashlib.sha256(f"careernova-c3:{account['key']}".encode()).hexdigest()


def ensure_schema(db):
    for statement in SCHEMA:
        db.execute(statement)


def _consented(db, account):
    return bool(profile.load_row(db, account)["research_consent"])


def _require_consent(db, account):
    if not _consented(db, account):
        raise HTTPException(403, "Turn on research consent in your Profile to share feedback.")


class FeedbackInput(BaseModel):
    candidate_id: str = Field(min_length=1, max_length=200)
    job: str = Field(min_length=1, max_length=200)
    ranking: int = Field(ge=1, le=50)
    fit_score: float = Field(ge=0, le=100)
    verdict: Literal["fits", "not_fit", "clear"]


class StudyInput(BaseModel):
    section: Literal[SECTIONS]
    clarity: int = Field(ge=1, le=5)
    trust: int = Field(ge=1, le=5)
    usefulness: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=500)


@router.get("/feedback", summary="Your fits / doesn't-fit answers for one recommendation, plus consent status")
def get_feedback(account: profile.Account, candidate_id: str):
    with repository.connection() as db:
        ensure_schema(db)
        rows = db.execute("SELECT job, verdict FROM c3_feedback WHERE participant=? AND candidate_id=?",
                          (participant(account), candidate_id)).fetchall()
        return {"consent": _consented(db, account),
                "items": {row["job"]: "fits" if row["verdict"] > 0 else "not_fit" for row in rows}}


@router.put("/feedback", dependencies=profile.write_access, summary="Save or clear a fits / doesn't-fit answer")
def put_feedback(body: FeedbackInput, account: profile.Account):
    now, who = int(time.time()), participant(account)
    with repository.connection() as db:
        ensure_schema(db)
        _require_consent(db, account)
        if body.verdict == "clear":
            db.execute("DELETE FROM c3_feedback WHERE participant=? AND candidate_id=? AND job=?", (who, body.candidate_id, body.job))
        else:
            db.execute("""INSERT INTO c3_feedback VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                          ON CONFLICT(participant, candidate_id, job) DO UPDATE SET
                          ranking=excluded.ranking, fit_score=excluded.fit_score, verdict=excluded.verdict,
                          updated_at=excluded.updated_at""",
                       (who, body.candidate_id, body.job, body.ranking, body.fit_score,
                        1 if body.verdict == "fits" else -1, now, now))
    return {"ok": True}


@router.get("/study", summary="Your user-study answers and consent status")
def get_study(account: profile.Account):
    with repository.connection() as db:
        ensure_schema(db)
        rows = db.execute("SELECT section, clarity, trust, usefulness, comment FROM c3_study WHERE participant=?",
                          (participant(account),)).fetchall()
        return {"consent": _consented(db, account), "sections": list(SECTIONS),
                "answers": {row["section"]: dict(row) for row in rows}}


@router.put("/study", dependencies=profile.write_access, summary="Save one section's clarity / trust / usefulness ratings")
def put_study(body: StudyInput, account: profile.Account):
    now = int(time.time())
    comment = (body.comment or "").strip() or None
    with repository.connection() as db:
        ensure_schema(db)
        _require_consent(db, account)
        db.execute("""INSERT INTO c3_study VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                      ON CONFLICT(participant, section) DO UPDATE SET clarity=excluded.clarity, trust=excluded.trust,
                      usefulness=excluded.usefulness, comment=excluded.comment, updated_at=excluded.updated_at""",
                   (participant(account), body.section, body.clarity, body.trust, body.usefulness, comment, now, now))
    return {"ok": True}
