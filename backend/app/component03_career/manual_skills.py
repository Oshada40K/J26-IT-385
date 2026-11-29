"""Tools a student adds by hand on the Career prediction page, merged with Component 1's CV skills.

Component 1 currently recognises mainly IT skills, so a doctor's or driver's CV can produce an
empty assessment ("skills": []). The page lets the student add the tools they use (e.g. Epic
Systems, MEDITECH, AutoCAD) with a level 1-5. The browser sends them in the
X-Career-Manual-Skills header (JSON list) on every career request, so every section uses the
same profile. They are self-reported: the insights treat them as LOW evidence confidence.
Nothing is stored on the server.
"""
import json
from urllib.parse import unquote

from fastapi import HTTPException

from . import skill_resolver
from .job_matching_training_output import inference

HEADER = "x-career-manual-skills"
MAX_SKILLS = 40
NO_SKILLS = ("NO_RECOGNISED_SKILLS: No skills the career model can use were found in your CV. "
             "Add the tools you use (for example Epic Systems, MEDITECH, AutoCAD) with “Add your tools” below.")


def from_request(request):
    raw = request.headers.get(HEADER)
    if not raw:
        return []
    try:
        items = json.loads(unquote(raw))       # the browser URL-encodes it (headers must be ASCII)
        skills = [{"name": str(i["name"]).strip()[:120], "level": float(i["level"])} for i in items[:MAX_SKILLS]]
    except (ValueError, TypeError, KeyError):
        raise HTTPException(422, "X-Career-Manual-Skills must be a JSON list of {name, level}")
    if any(not s["name"] or not 1 <= s["level"] <= 5 for s in skills):
        raise HTTPException(422, "Each added tool needs a name and a level from 1 to 5")
    return skills


def empty_assessment(payload):
    return isinstance(payload, dict) and "skills" in payload and payload.get("skills") == []


def as_profile(candidate_id, skills):
    return {"schema_version": "1.0", "candidate_id": candidate_id, "technical_skills": skills}


def merge(profile, manual):
    """CV skills plus added tools; an added tool replaces a CV skill with the same catalogue name."""
    if not manual:
        return profile
    key = lambda name: inference.tech_key(name)
    added = {key(s["name"]): s for s in manual}
    kept = [s for s in profile["technical_skills"] if key(s["name"]) not in added]
    return {**profile, "technical_skills": kept + list(added.values())}


def require_recognised(profile):
    """422 with a clear message when no skill maps to the O*NET catalogue (instead of a 502)."""
    for item in profile["technical_skills"]:
        if item["level"] > 0 and (inference.tech_key(item["name"]) in inference.IDF or skill_resolver.resolve(item["name"])):
            return
    raise HTTPException(422, NO_SKILLS)


def search_tools(query, limit=12):
    """O*NET tool names matching a search, most widely used first (for the "Add your tools" picker)."""
    q = inference.norm(query)
    if len(q) < 2:
        return []
    uses = skill_resolver._keys()
    hits = [k for k in uses if q in k]
    hits.sort(key=lambda k: (not k.startswith(q) and f" {q}" not in k, -uses[k], len(k)))
    return [{"name": inference.TECH_LABELS.get(k, k), "occupations": uses[k]} for k in hits[:limit]]
