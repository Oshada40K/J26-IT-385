# Owner: Dewmi - Component 04.
# Career Readiness Assessment: chooses the skills to ask about, stores submissions and builds the
# explainable analysis (gap analysis, priorities, resources, roadmap, readiness) from the latest
# Component 01 CV assessment and the stored form. See analysis.py for the methods.
import os
import re
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

import httpx

from . import c3_link, certificate_check, evidence_check, repository
from .errors import EvidenceError, ModelsUnavailable

MIN_SKILLS, MAX_SKILLS = 10, 15

# Form options -> learning_resources.csv resource types used by c4_engine.
RESOURCE_TYPE = {
    "hands_on_projects": "project", "interactive_exercises": "project", "video_tutorials": "video",
    "online_courses": "course", "instructor_led": "course", "reading": "documentation",
    "group_learning": "mixed", "other": "mixed",
}
WEEKLY_HOURS = {"1-3": 2.0, "4-6": 5.0, "7-10": 8.5, "11-15": 13.0, "15+": 18.0}


class CareerNotSupported(ValueError):
    pass


@lru_cache(maxsize=1)
def engine():
    # Imported lazily so a data problem only affects C4 endpoints, never app startup.
    # Trained models are loaded on the first analysis, not here.
    from .analysis import C4Analyzer
    return C4Analyzer()


def careers():
    occ = engine().occ
    return [{"career_id": c, "career_name": n} for c, n in sorted(zip(occ.career_id, occ.career_name), key=lambda x: x[1])]


def resolve_career(career_id=None, career_name=None):
    eng = engine()
    cid = career_id or eng.title_to_code.get(" ".join(str(career_name or "").lower().split()))
    if cid not in eng.req_by_career:
        label = career_name or career_id
        raise CareerNotSupported(f"'{label}' is not one of the {len(eng.req_by_career)} IT careers covered by Component 4.")
    return cid, eng.career_name[cid]


def assessment_skills(career_id, c1_skills):
    """Pick 10-15 unique skills: the career's O*NET requirements first, then other skills from the CV."""
    eng = engine()
    cv_levels = {}
    for skill in c1_skills:
        sid, _ = eng.map_skill(skill["name"])
        if sid:
            cv_levels[sid] = max(cv_levels.get(sid, 0), skill.get("level") or 0)

    req = eng.req_by_career[career_id].sort_values(["is_essential", "importance"], ascending=False)
    # Required skills already in the CV are kept first if the list ever needs trimming.
    required = sorted(dict.fromkeys(req.skill_id), key=lambda s: s not in cv_levels)[:MAX_SKILLS]
    required_set = set(required)
    extra = sorted((s for s in cv_levels if s not in required_set), key=lambda s: -cv_levels[s])
    chosen = required + extra[:MAX_SKILLS - len(required)]
    # Keep the display order by importance for required skills, then CV extras.
    order = {s: i for i, s in enumerate(dict.fromkeys(req.skill_id))}
    chosen.sort(key=lambda s: (s not in required_set, order.get(s, 0)))
    return [dict(skill_id=s, skill_name=eng.name[s], skill_level=eng.level[s],
                 in_cv=s in cv_levels, career_requirement=s in required_set) for s in chosen]


def _resource_preferences(methods):
    types = list(dict.fromkeys(RESOURCE_TYPE[m] for m in methods))
    return types[0], (types[1] if len(types) > 1 else types[0])


def c1_profile(candidate_id):
    """Latest Component 01 CV assessment in c4_engine's c1_json format (read-only)."""
    empty = {"candidate_id": candidate_id, "skills": [], "assessment_id": None, "created_at": None}
    if not candidate_id:
        return empty
    from app.component01_skill.repository import latest_assessment
    details = latest_assessment(candidate_id)
    if not details:
        return empty
    skills = [{"name": s["name"], "level": s.get("level", 0), "confidence": s.get("confidence")}
              for s in details.get("skills", []) if s.get("name")]
    return {"candidate_id": candidate_id, "skills": skills,
            "assessment_id": details.get("assessment_id"), "created_at": details.get("created_at")}


def _c3_inputs(c3_snapshot, candidate_id):
    """Stored c3_snapshot -> (c3_json, rule) for analyze_assessment; ({}, None) for legacy assessments."""
    if not c3_snapshot:
        return {}, None
    return c3_link.snapshot_to_c3_json(c3_snapshot, candidate_id), c3_snapshot.get("rule")


def _readiness_snapshot(c1, form, c3_snapshot=None):
    c3, rule = _c3_inputs(c3_snapshot, form.get("candidate_id"))
    try:
        return engine().analyze_assessment(c1, form, c3=c3, c3_rule=rule)["readiness"]["score"]
    except ModelsUnavailable:
        return None


def c3_view(c3_snapshot):
    """The Component 03 source shown to the student, or None for legacy assessments."""
    eng = engine()
    return c3_link.public_view(c3_snapshot, eng.req_by_career, eng.career_name) if c3_snapshot else None


def save_assessment(submission, candidate_id, c3_snapshot):
    """c3_snapshot: from c3_link.selected_career (the router calls Component 03 on the server). The career is
    always c3_snapshot["selected_career_id"]; the router rejects a different career_id in the body (409)."""
    eng = engine()
    unknown = [c.skill_id for c in submission.confidence if c.skill_id not in eng.name]
    if unknown:
        raise ValueError(f"Unknown skill IDs: {unknown}")
    career_id, career_name = resolve_career(c3_snapshot["selected_career_id"])
    prefs = submission.preferences
    preferred, secondary = _resource_preferences(prefs.learning_methods)
    # Same shape as c4_engine's form_json, plus the raw form answers.
    form = {
        "candidate_id": candidate_id,
        "career_id": career_id,
        "confidence": [c.model_dump() for c in submission.confidence],
        "preferences": {
            "learning_methods": prefs.learning_methods,
            "learning_methods_other": (prefs.learning_methods_other or "").strip() or None,
            "weekly_hours": prefs.weekly_hours,
            "weekly_study_hours": WEEKLY_HOURS[prefs.weekly_hours],
            "preferred_resource_type": preferred,
            "secondary_resource_type": secondary,
        },
        "activity": submission.experience.model_dump(),
    }
    c1 = c1_profile(candidate_id)
    previous = repository.latest_for(candidate_id) if candidate_id else None
    record = {
        "assessment_id": uuid4().hex,
        "candidate_id": candidate_id,
        "career_id": career_id,
        "career_name": career_name,
        "submitted_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "previous_assessment_id": previous["assessment_id"] if previous else None,
        "c1_assessment_id": c1["assessment_id"],
        "readiness_score": _readiness_snapshot(c1, form, c3_snapshot),
        "form": form,
        "career_source": c3_link.CAREER_SOURCE_C3,
        "c3_snapshot": c3_snapshot,
    }
    repository.save(record)
    return {**record, "status": "submitted"}


def cv_levels(c1):
    """{skill_id: highest Component 01 level (0-5)} for the CV skills in the C4 catalogue."""
    eng, levels = engine(), {}
    for skill in c1.get("skills", []):
        sid, _ = eng.map_skill(skill["name"])
        if sid:
            levels[sid] = max(levels.get(sid, 0.0), float(skill.get("level") or 0))
    return levels


# Evidence status shown for a skill with several items (best wins) and source labels for the UI.
EVIDENCE_STATUS_ORDER = {"rejected": 0, "pending": 1, "provisional": 2, "verified": 3}
EVIDENCE_SOURCE = {"github": "GitHub (provisional)"}      # certificates: certificate_check.view gives the source


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _safe_file_name(name):
    """Display name only (the stored file is named after the evidence ID)."""
    return re.sub(r"[^A-Za-z0-9._ -]", "_", Path(name or "certificate").name)[:100]


RECHECKABLE = ("github",)            # certificates are never re-checked by their link: they take the certificate check


def can_recheck(item):
    """GitHub links can be checked again (e.g. GitHub was unreachable) until Component 01 or a reviewer decides."""
    return ((item.get("proof_type") or item["type"]) in RECHECKABLE and item["status"] != "verified"
            and not item.get("reviewed_at"))


def public_evidence(item):
    """Evidence as returned to the student (the private file path is never exposed). Certificates are shown as the
    system counts them now (certificate_check.view); the stored status is returned unchanged as stored_status."""
    out = {k: v for k, v in item.items() if k not in ("file_path", "verified_by_c1_assessment_id", "check_json",
                                                      "check_rule", "check_stage")}
    out["proof_type"] = item.get("proof_type") or item["type"]
    out["created_at"] = item.get("created_at") or item["submitted_at"]
    out["skill_name"] = engine().name.get(item["skill_id"], item["skill_id"])
    out["can_recheck"] = can_recheck(item)
    out["stored_status"] = item["status"]
    if not certificate_check.is_certificate(item):
        out["usable_level"] = _usable_level(item)
        return out
    v = certificate_check.view(item, out["skill_name"], certificate_check.retry_lock(item["candidate_id"], item["skill_id"]))
    step = certificate_check.check_step(v["state"])
    course = None
    if item.get("resource_id"):
        try:
            course = certificate_check.linked_resource(item["skill_id"], item["resource_id"], out["skill_name"])
        except EvidenceError:
            course = None                                    # the course has left the dataset since
    out.update(status=v["status"], status_reason=v["reason"], usable_level=v["level"],
               check_details=list(item["check_details"]) + ([step] if step else []),
               certificate=dict(state=v["state"], label=v["label"], check_available=v["check_available"],
                                can_take_check=v["can_take_check"], check_stage=v["check_stage"],
                                questions=v["questions"], level_if_passed=v["level_if_passed"],
                                locked_lessons=(v["lock"] or {}).get("titles", []), course=course,
                                last_check={k: (item.get("check_json") or {}).get(k) for k in
                                            ("result", "correct", "total", "stage", "level", "checked_at")}
                                if item.get("check_json") else None,
                                legacy=item.get("check_rule") != certificate_check.RULE))
    return out


def github_usernames(candidate_id):
    """The student's GitHub usernames found by Component 01 in the latest CV assessment (read-only)."""
    if not candidate_id:
        return []
    from app.component01_skill.repository import latest_assessment
    details = latest_assessment(candidate_id) or {}
    return sorted({p["handle"] for p in details.get("external_profiles") or []
                   if isinstance(p, dict) and p.get("platform") == "github" and p.get("handle")})


def submit_evidence(submission, candidate_id, upload=None):
    """Store optional proof for a skill, run the simple checks (evidence_check.py), send it to
    Component 01 when connected, and regenerate the roadmap. upload = (file_name, bytes) for
    certificate_file. Proof is optional and never blocks the roadmap."""
    eng = engine()
    if submission.skill_id not in eng.name:
        raise EvidenceError(f"Unknown skill_id '{submission.skill_id}'. Use a skill from the C4 skills catalogue.")
    proof_type = submission.proof_type or submission.type
    file_name, content = upload or (None, None)
    url = evidence_check.validate_submission(proof_type, submission.url, file_name, content, submission.description)
    course = None
    if submission.resource_id:
        if proof_type not in certificate_check.CERTIFICATE_TYPES:
            raise EvidenceError("Only a certificate can be linked to a course.")
        course = certificate_check.linked_resource(submission.skill_id, submission.resource_id, eng.name[submission.skill_id])
    evidence_id, now, stored = uuid4().hex, _now(), None
    if proof_type == "certificate_file":                     # private folder, never a public/static one
        folder = repository.evidence_dir()
        folder.mkdir(parents=True, exist_ok=True)
        stored = evidence_id + evidence_check.file_extension(file_name, content)
        (folder / stored).write_bytes(content)
    record = {
        "evidence_id": evidence_id, "candidate_id": candidate_id, "skill_id": submission.skill_id,
        "type": proof_type, "proof_type": proof_type, "url": url or "", "file_path": stored,
        "file_name": _safe_file_name(file_name) if stored else None,
        "description": (submission.description or "").strip() or None,
        **evidence_check.check(proof_type, url, eng.name[submission.skill_id], github_usernames(candidate_id),
                               file_name=file_name, file_size=len(content) if content else None),
        "submitted_at": now, "created_at": now,
        "cv_level_at_submission": cv_levels(c1_profile(candidate_id)).get(submission.skill_id, 0.0),
    }
    if proof_type in certificate_check.CERTIFICATE_TYPES:     # counts only after the certificate check
        record.update(check_rule=certificate_check.RULE, resource_id=course["resource_id"] if course else None,
                      check_stage=course["level"] if course else certificate_check.DEFAULT_STAGE)
    repository.save_evidence(record)
    send_to_component01(record)
    return {**public_evidence(repository.get_evidence(evidence_id)), "analysis": regenerate(candidate_id)}


def recheck_evidence(evidence_id, owner):
    """"Check again": re-runs the link checks (for example after GitHub was unreachable, or after the student
    added their GitHub username in Component 01) and regenerates the roadmap."""
    item = _own_evidence(evidence_id, owner)
    proof_type = item.get("proof_type") or item["type"]
    if proof_type not in RECHECKABLE:
        raise EvidenceError("Certificates are not checked again by their link or file: they count after you pass the "
                            "certificate check, or when a reviewer or Component 01 confirms them.", 400)
    if not can_recheck(item):
        raise EvidenceError("This proof has already been decided, so it cannot be checked again.", 409)
    url = item["url"]
    if proof_type == "github":                               # older rows may still end with ".git" etc.
        url = evidence_check.normalize_github_url(url) or url
    result = evidence_check.check(proof_type, url, engine().name.get(item["skill_id"], item["skill_id"]),
                                  github_usernames(owner))
    repository.update_evidence(evidence_id, url=url, **result)
    send_to_component01(repository.get_evidence(evidence_id))
    return {**public_evidence(repository.get_evidence(evidence_id)), "analysis": regenerate(owner)}


def review_allowed():
    return os.getenv("C4_ALLOW_REVIEW", "").strip() == "1"


def review_evidence(evidence_id, decision, level=None, note=None):
    """Manual reviewer decision (only when C4_ALLOW_REVIEW=1; the router enforces it). Approved proof is
    provisional at `level` (default and maximum 3/5: C4 never goes above the provisional cap; Component 01
    is the main verifier). Rejected proof adds nothing."""
    if not review_allowed():
        raise EvidenceError("Reviewing is turned off. Set C4_ALLOW_REVIEW=1 on the backend to enable it.", 403)
    item = repository.get_evidence(evidence_id)
    if not item:
        raise EvidenceError("Evidence not found.", 404)
    if item["status"] == "verified":
        raise EvidenceError("This proof was already verified by Component 01.", 409)
    note = (note or "").strip() or None
    approved = decision == "approve"
    level = min(float(level or evidence_check.PROVISIONAL_LEVEL_LINK), evidence_check.PROVISIONAL_LEVEL_LINK)
    steps = [s for s in item["check_details"] if s.get("check") != "Reviewer check"]
    steps.append({"check": "Reviewer check", "result": "passed" if approved else "failed",
                  "detail": note or ("A reviewer approved this proof." if approved else "A reviewer rejected this proof.")})
    reason = (f"Approved by a reviewer. Counts as level {level:g}/5." if approved else "Rejected by a reviewer.") + (
        f" Note: {note}" if note else "")
    repository.update_evidence(evidence_id, status="provisional" if approved else "rejected",
                               provisional_level=level if approved else None, check_details=steps,
                               status_reason=reason, reviewed_at=_now(), review_note=note)
    return {**public_evidence(repository.get_evidence(evidence_id)), "analysis": regenerate(item["candidate_id"])}


def list_evidence(candidate_id):
    return [public_evidence(item) for item in repository.evidence_list(candidate_id)]


def _own_evidence(evidence_id, owner):
    item = repository.get_evidence(evidence_id)
    if not item:
        raise EvidenceError("Evidence not found.", 404)
    if item["candidate_id"] != owner:
        raise EvidenceError("You can only manage your own evidence.", 403)
    return item


def delete_evidence(evidence_id, owner):
    """Students can remove their own evidence; the roadmap is regenerated without it."""
    _own_evidence(evidence_id, owner)
    repository.delete_evidence(evidence_id)
    return {"deleted": True, "evidence_id": evidence_id, "analysis": regenerate(owner)}


def send_to_component01(evidence):
    """Ask Component 01 (the main verifier) to verify the proof.

    TODO(C1 integration): agree the contract with the Component 01 owner, then set the env var
    C1_EVIDENCE_ENDPOINT to the Component 01 URL. The evidence metadata (not the private file) is
    POSTed as JSON; a reply {"level": 0-5} marks the evidence "verified" at that level. When the
    variable is not set this is skipped silently and the provisional checks still apply.
    Returns the verified level or None."""
    endpoint = os.getenv("C1_EVIDENCE_ENDPOINT", "").strip()
    if not endpoint:
        return None
    payload = {k: evidence.get(k) for k in ("evidence_id", "candidate_id", "skill_id", "proof_type", "url",
                                            "file_name", "description")}
    try:
        response = httpx.post(endpoint, json=payload, timeout=5)
        response.raise_for_status()
        level = response.json().get("level")
    except (httpx.HTTPError, ValueError, AttributeError):
        return None                                          # Component 01 unavailable: keep the C4 result
    if isinstance(level, bool) or not isinstance(level, (int, float)) or not 0 <= level <= 5:
        return None
    steps = list(evidence.get("check_details") or []) + [
        {"check": "Component 01 check", "result": "passed", "detail": f"Component 01 confirmed level {level:g}/5."}]
    repository.update_evidence(evidence["evidence_id"], status="verified", verified_level=float(level),
                               verified_at=_now(), check_details=steps,
                               status_reason=f"Verified by Component 01 at level {level:g}/5.")
    return float(level)


def _usable_level(item):
    """Level (0-5) this evidence may add. C4's own checks never go above the provisional level. Certificates follow
    the certificate-check rule (certificate_check.view), applied here on read, so stored values are never changed."""
    if certificate_check.is_certificate(item):
        return certificate_check.view(item, item["skill_id"])["level"]
    if item["status"] == "verified":
        return item.get("verified_level")                   # from Component 01 (None: the CV already shows it)
    if item["status"] == "provisional":
        return min(item.get("provisional_level") or 0, evidence_check.PROVISIONAL_LEVEL_LINK)
    return None                                              # rejected, or a pending repository


def evidence_summary(candidate_id):
    """{skill_id: {status, level, source, detail, evidence_id}} using the best evidence per skill."""
    out, locks, names = {}, {}, engine().name
    for item in repository.evidence_list(candidate_id):     # oldest first, so later items win ties
        proof_type = item.get("proof_type") or item["type"]
        entry = out.setdefault(item["skill_id"], {"status": "none", "level": None, "source": None,
                                                  "detail": None, "evidence_id": None, "rank": -1})
        if certificate_check.is_certificate(item):           # the certificate rule, applied on read
            if item["skill_id"] not in locks:
                locks[item["skill_id"]] = certificate_check.retry_lock(candidate_id, item["skill_id"])
            v = certificate_check.view(item, names.get(item["skill_id"], item["skill_id"]), locks[item["skill_id"]])
            status, detail, level, source = v["status"], v["reason"], v["level"], v["source"]
        else:
            status, detail, level = item["status"], item.get("status_reason"), _usable_level(item)
            source = "Component 01 (verified)" if status == "verified" else EVIDENCE_SOURCE[proof_type]
        rank = EVIDENCE_STATUS_ORDER.get(status, 0)
        if rank >= entry["rank"]:
            entry.update(status=status, detail=detail, evidence_id=item["evidence_id"], rank=rank)
        if level is not None and (entry["level"] is None or level > entry["level"]):
            entry["level"] = float(level)
            entry["source"] = source
    for entry in out.values():
        entry.pop("rank")
    return out


TUTOR_SOURCE = "C4 lessons and quizzes"


def merge_tutor_evidence(evidence, candidate_id):
    """Adaptive tutor results as low-strength C4 evidence: the level demonstrated by mastered lesson stages
    (tutor.demonstrated_level, already capped at C4_TUTOR_RULES tutor_level_cap, default 3/5). It is used only when
    it is higher than the level from the CV or other proof, and it never changes the status of existing proof."""
    from .tutor import rules                                 # local import: tutor.py has no service dependency
    cap = rules()["tutor_level_cap"]
    for sid, row in repository.skill_learning(candidate_id).items():
        level = min(float(row.get("demonstrated_level") or 0), cap)
        if level <= 0:
            continue
        entry = evidence.get(sid)
        if entry is None:
            evidence[sid] = {"status": "provisional", "level": level, "source": TUTOR_SOURCE, "tutor_only": True,
                             "detail": f"Demonstrated in C4 lesson quizzes up to level {level:g}/5 (practice evidence, not verified).",
                             "evidence_id": None}
        elif entry.get("level") is None or level > entry["level"]:
            entry = dict(entry, level=level, source=TUTOR_SOURCE)
            if EVIDENCE_STATUS_ORDER.get(entry.get("status"), 0) < EVIDENCE_STATUS_ORDER["provisional"]:
                entry["status"] = "provisional"
            evidence[sid] = entry
    return evidence


def regenerate(candidate_id):
    """Regenerated analysis for the candidate's latest assessment (None if there is none yet)."""
    record = repository.latest_for(candidate_id)
    if not record:
        return None
    try:
        return analysis(record)
    except ModelsUnavailable:
        return None


def sync_evidence(candidate_id, c1=None):
    """Pending or provisional proof becomes "verified" when the latest Component 01 CV level for that
    skill is higher than when the proof was submitted. Returns the newly verified skill IDs."""
    open_items = [e for e in repository.evidence_list(candidate_id) if e["status"] in ("pending", "provisional")]
    if not open_items:
        return []
    c1 = c1 or c1_profile(candidate_id)
    levels, now, verified = cv_levels(c1), _now(), []
    for item in open_items:
        if levels.get(item["skill_id"], 0.0) > item["cv_level_at_submission"]:
            repository.set_evidence_status(item["evidence_id"], "verified", now, c1["assessment_id"])
            repository.update_evidence(item["evidence_id"],
                                       status_reason="Confirmed: your updated CV in Component 01 now shows this skill.")
            verified.append(item["skill_id"])
    return verified


def on_c1_assessment_updated(candidate_id):
    """Call when Component 01 saves new CV results for candidate_id: verifies pending proof and
    regenerates the roadmap with analysis() (the existing regeneration path).

    TODO(C1 integration): Component 01 should call this right after
    `repository.save_assessment(...)` in app/component01_skill/services/profile_service.py.
    Component 01 belongs to another team member, so it is not connected here. Until it is,
    analysis() runs sync_evidence() before every C4 analysis, so verification still happens the
    next time the student opens their roadmap."""
    verified = sync_evidence(candidate_id)
    record = repository.latest_for(candidate_id)
    return {"verified_skills": verified, "analysis": analysis(record) if record else None}


def analysis(record):
    """Recomputed on every request from the latest CV assessment, so the roadmap updates when the
    student's CV skills change (Component 01) or when they submit an updated assessment.
    Evidence is optional: with none uploaded the roadmap is built from CV evidence + the form."""
    c1 = c1_profile(record["candidate_id"])
    sync_evidence(record["candidate_id"], c1)        # fallback until Component 01 calls on_c1_assessment_updated
    evidence = merge_tutor_evidence(evidence_summary(record["candidate_id"]), record["candidate_id"])
    snapshot = record.get("c3_snapshot")
    c3, rule = _c3_inputs(snapshot, record["candidate_id"])
    out = engine().analyze_assessment(c1, record["form"], evidence, c3=c3, c3_rule=rule)
    # New fields only: where the target career came from (Component 03 rank/score, or a legacy student choice).
    out["career_source"] = record.get("career_source") or repository.LEGACY_CAREER_SOURCE
    out["c3_recommendation"] = c3_view(snapshot)
    previous = repository.get(record["previous_assessment_id"]) if record.get("previous_assessment_id") else None
    changes = []
    if record.get("c1_assessment_id") and c1["assessment_id"] and c1["assessment_id"] != record["c1_assessment_id"]:
        changes.append("Your CV assessment was updated after you submitted this form. The analysis uses your latest CV evidence.")
    out["assessment"] = {
        "assessment_id": record["assessment_id"], "submitted_at": record["submitted_at"],
        "readiness_at_submission": record.get("readiness_score"),
        "previous": None if not previous else {
            "assessment_id": previous["assessment_id"], "submitted_at": previous["submitted_at"],
            "career_name": previous["career_name"], "readiness_score": previous.get("readiness_score")},
        "cv_assessment_id": c1["assessment_id"], "cv_assessed_at": c1["created_at"],
        "history": repository.history(record["candidate_id"]),
        "changes": changes,
    }
    return out
