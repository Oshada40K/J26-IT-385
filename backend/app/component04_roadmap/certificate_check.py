# Owner: Dewmi - Component 04.
"""The system's certificate check: how an uploaded certificate (link or file) can count in the roadmap.

C4 cannot verify a certificate: links are never opened, files are never read, and no issuer is contacted. So every
certificate is "Uploaded, not verified" and counts nothing on its own. It counts only when one of these happens:
- the student passes the certificate check below: level min(stage level, 3)/5;
- a reviewer approves it (C4_ALLOW_REVIEW=1, service.review_evidence): at most 3/5, unchanged;
- Component 01 verifies it, or the updated CV shows the skill (service.sync_evidence): unchanged.

The certificate check uses only the curated lessons' diagnostic questions (curriculum/), never AI-generated ones.
It covers every topic from Beginner up to the check's stage: the stage of the linked dataset course or certification
(resource_id), or Beginner when no course is linked. The pass mark is the tutor's diagnostic_pass (80%).

No unlimited guessing: after a failed check the system assigns the lessons for the topics with a wrong answer, and
the check unlocks again only after the student passes each of those lessons' quizzes again. The lock is stored per
student and skill (c4_certificate_locks), so a new upload or deleting the certificate does not reset it. The answers
are never shown after a certificate check, only which topics were missed.

The rule is applied when evidence is READ (view), so rows saved before it keep their stored values; they are shown
with a reason that explains why they now need the check.
"""
from datetime import datetime, timezone
from functools import lru_cache

from . import curriculum, repository, tutor
from .errors import EvidenceError
from .evidence_check import PROVISIONAL_LEVEL_LINK

CERTIFICATE_TYPES = ("certificate_link", "certificate_file")
RULE = "certificate_check"                   # check_rule stored on certificates saved under this rule
LINKABLE_TYPES = ("course", "certification")
DEFAULT_STAGE = "Beginner"
LABEL_UNVERIFIED = "Uploaded, not verified"
LABEL_NO_CHECK = "No check available yet for this skill"
LABEL_REVIEWED = "Approved by a reviewer"
LABEL_REJECTED = "Rejected by a reviewer"
LABEL_VERIFIED = "Verified by Component 01"
LABEL_CV = "Confirmed by your updated CV"
SOURCE_PASSED = "Certificate (certificate check passed)"
SOURCE_REVIEWED = "Certificate (reviewer approved)"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@lru_cache(maxsize=1)
def bank():
    return curriculum.load()                 # curated lessons only: AI-generated questions are never used here


def is_certificate(item):
    return (item.get("proof_type") or item["type"]) in CERTIFICATE_TYPES


def has_check(skill_id):
    return any(t.get("diagnostic") for t in bank().get(skill_id) or [])


def scope_topics(skill_id, stage):
    """Topics the check covers: every curated topic from Beginner up to `stage` that has diagnostic questions."""
    return [t for t in bank().get(skill_id) or []
            if tutor.STAGE_ORD[t["stage"]] <= tutor.STAGE_ORD[stage] and t.get("diagnostic")]


def stage_of(item):
    return item.get("check_stage") or DEFAULT_STAGE


def level_for(stage, cfg=None):
    """The level a passed check gives: the stage's level, capped like tutor evidence (tutor_level_cap, 3/5)."""
    cfg = cfg or tutor.rules()
    return float(min(cfg["stage_levels"][stage], cfg["tutor_level_cap"], PROVISIONAL_LEVEL_LINK))


def linked_resource(skill_id, resource_id, skill_name):
    """The dataset course or certification a certificate is linked to. 400 when it does not exist, is not a course
    or certification, was excluded, or belongs to another skill (a certificate for another course gives nothing)."""
    from . import service                    # lazy: service imports this module
    eng = service.engine()
    rows = eng.res[eng.res.resource_id == resource_id]
    if rows.empty:
        raise EvidenceError(f"Unknown course '{resource_id}'. Choose a course or certification from the list.")
    row = rows.iloc[0]
    if row.resource_type not in LINKABLE_TYPES:
        raise EvidenceError(f"'{row.title}' is a {row.resource_type}, not a course or certification.")
    if row.skill_id != skill_id:
        raise EvidenceError(f"This course is for {eng.name.get(row.skill_id, row.skill_id)}, not {skill_name}, so it "
                            "cannot be linked to this certificate.")
    return dict(resource_id=row.resource_id, title=row.title, type=row.resource_type, level=row.level,
                provider=str(row.provider_type))


def linkable_courses(skill_id):
    """The courses and certifications a certificate for this skill can be linked to (excluded ones are never listed)."""
    from . import service
    eng = service.engine()
    rows = eng.res[(eng.res.skill_id == skill_id) & eng.res.resource_type.isin(LINKABLE_TYPES)]
    rows = rows.sort_values(["level", "title", "resource_id"], key=lambda c: c.map(tutor.STAGE_ORD) if c.name == "level" else c)
    return [dict(resource_id=r.resource_id, title=r.title, type=r.resource_type, level=r.level,
                 provider=str(r.provider_type)) for r in rows.itertuples()]


# ---------------------------------------------------------------------------------------------- retry lock
def retry_lock(owner, skill_id):
    """None when no lock is stored, else {locked, assigned, remaining, failed_at}. An assigned topic is done when its
    quiz was passed AFTER the failed check: state mastered, source quiz and more quiz attempts than at the failure."""
    row = repository.certificate_lock(owner, skill_id)
    if not row or not row["assigned"]:
        return None
    titles = {t["id"]: t["title"] for t in bank().get(skill_id) or []}
    progress = repository.topic_progress(owner, skill_id)
    remaining = []
    for tid, attempts in row["assigned"].items():
        if tid not in titles:
            continue                         # a topic removed from the curated bank cannot be assigned
        p = progress.get(tid) or {}
        if not (p.get("state") == "mastered" and p.get("source") == "quiz" and int(p.get("attempts") or 0) > int(attempts)):
            remaining.append(tid)
    assigned = [tid for tid in row["assigned"] if tid in titles]
    return dict(locked=bool(remaining), assigned=assigned, remaining=remaining, failed_at=row["failed_at"],
                titles=[titles[t] for t in remaining], assigned_titles=[titles[t] for t in assigned])


def _quoted(titles):
    return ", ".join(f"'{t}'" for t in titles)


def lock_text(skill_name, lock):
    return (f"The certificate check for {skill_name} is locked until you finish the lessons the system assigned after "
            f"the last failed check: {_quoted(lock['titles'])}. Pass each lesson's quiz in the Learning tab and the "
            "check opens again. Each stage has only a few questions, so the check cannot simply be retried by guessing.")


# ---------------------------------------------------------------------------------------------- the rule, applied on read
def _legacy_note(item):
    """Why a certificate saved before the check rule now needs the check (stored values are never changed)."""
    if item.get("check_rule") == RULE:
        return ""
    proof_type = item.get("proof_type") or item["type"]
    if proof_type == "certificate_file":
        return ("This certificate file was added before the certificate check existed. It used to count as level 2/5 "
                "straight away, but a file cannot be checked by C4, so it now counts only after the certificate check. ")
    if item["status"] == "provisional":
        return (f"This certificate link was added before the certificate check existed. It used to count as level "
                f"{(item.get('provisional_level') or 3):g}/5 because its site is on the known list, but a site name "
                "does not prove a certificate, so it now counts only after the certificate check. ")
    return ("This certificate link was added before the certificate check existed. Like every certificate, it now "
            "counts after the certificate check. ")


def no_check_text(skill_name):
    return (f"There is no check for {skill_name} in C4 yet, so this certificate does not count on its own. It still "
            "counts when a reviewer approves it, or when your updated CV in Component 01 shows the skill. "
            f"Next step: a GitHub repository of yours that uses {skill_name} can count now (add it as GitHub proof).")


def view(item, skill_name, lock=None, cfg=None):
    """The certificate as the system counts it now. Returns {state, label, status, level, reason, source,
    check_available, can_take_check, check_stage, level_if_passed, questions}. The stored row is not changed."""
    stage = stage_of(item)
    out = dict(check_available=has_check(item["skill_id"]), can_take_check=False, check_stage=stage,
               level_if_passed=level_for(stage, cfg), questions=0, lock=None)
    if out["check_available"]:
        out["questions"] = sum(len(t["diagnostic"]) for t in scope_topics(item["skill_id"], stage))
    if item["status"] == "verified":
        return dict(out, state="verified", label=LABEL_VERIFIED if item.get("verified_level") is not None else LABEL_CV,
                    status="verified", level=item.get("verified_level"), reason=item.get("status_reason"),
                    source="Component 01 (verified)")
    if item.get("reviewed_at"):
        approved = item["status"] == "provisional"
        return dict(out, state="reviewer_approved" if approved else "reviewer_rejected",
                    label=LABEL_REVIEWED if approved else LABEL_REJECTED, status=item["status"],
                    level=min(item.get("provisional_level") or 0, PROVISIONAL_LEVEL_LINK) if approved else None,
                    reason=item.get("status_reason"), source=SOURCE_REVIEWED if approved else None)
    legacy = _legacy_note(item)
    if not out["check_available"]:
        return dict(out, state="no_check", label=LABEL_NO_CHECK, status="pending", level=None,
                    reason=legacy + no_check_text(skill_name), source=None)
    result = item.get("check_json") or {}
    if result.get("result") == "passed":
        level = min(float(result.get("level") or 0), out["level_if_passed"])
        return dict(out, state="check_passed", label=LABEL_UNVERIFIED, status="provisional", level=level,
                    reason=(f"Certificate check passed ({result['correct']}/{result['total']} correct, "
                            f"{result['stage']} topics), so this certificate counts as level {level:g}/5 for "
                            f"{skill_name}. It is still not verified: C4's own checks count at most 3/5, and "
                            "Component 01 or a reviewer can confirm a higher level."),
                    source=SOURCE_PASSED)
    if lock and lock["locked"]:
        failed = (f"Certificate check: {result['correct']}/{result['total']} correct, below the pass mark, so this "
                  "certificate does not count. " if result.get("result") == "failed" else "")
        return dict(out, state="check_locked", label=LABEL_UNVERIFIED, status="pending", level=None,
                    reason=legacy + failed + lock_text(skill_name, lock), source=None, lock=lock)
    count = out["questions"]
    plan = (f"Take the certificate check for {skill_name}: {count} questions on {_stages(stage)} topics, pass mark "
            f"{(cfg or tutor.rules())['diagnostic_pass']:.0%}. Passing counts as level {out['level_if_passed']:g}/5.")
    if result.get("result") == "failed":
        reason = (f"The last certificate check was {result['correct']}/{result['total']} correct, so this certificate "
                  f"does not count yet. You finished the assigned lessons, so you can take the check again. {plan}")
    else:
        reason = legacy + ("" if legacy else f"{LABEL_UNVERIFIED}: this certificate does not count on its own. ") + plan
    return dict(out, state="check_failed" if result.get("result") == "failed" else "not_checked", label=LABEL_UNVERIFIED,
                status="pending", level=None, reason=reason, source=None, can_take_check=True)


def _stages(stage):
    stages = tutor.STAGES[:tutor.STAGE_ORD[stage] + 1]
    return " and ".join(s for s in stages) if len(stages) < 3 else "Beginner, Intermediate and Advanced"


def check_step(state):
    """The computed "Certificate check" line shown with the other checks (not stored)."""
    detail = {
        "check_passed": ("passed", "You passed the system's certificate check."),
        "check_failed": ("failed", "The last certificate check was below the pass mark. You can take it again."),
        "check_locked": ("failed", "The last certificate check was below the pass mark. It opens again after the "
                                   "assigned lessons."),
        "not_checked": ("not_checked", "You have not taken the certificate check yet."),
        "no_check": ("not_checked", "C4 has no certificate check for this skill yet."),
    }.get(state)
    return None if not detail else {"check": "Certificate check", "result": detail[0], "detail": detail[1]}


# ---------------------------------------------------------------------------------------------- taking the check
def _checkable(item, owner):
    from . import service
    if not is_certificate(item):
        raise EvidenceError("Only certificates have a certificate check. GitHub proof is checked automatically.", 400)
    name = service.engine().name.get(item["skill_id"], item["skill_id"])
    v = view(item, name, retry_lock(owner, item["skill_id"]))
    messages = {
        "verified": "This certificate is already verified, so there is nothing to check.",
        "reviewer_approved": "A reviewer has already decided on this certificate.",
        "reviewer_rejected": "A reviewer has already decided on this certificate.",
        "check_passed": "You have already passed the certificate check for this certificate.",
    }
    if v["state"] in messages:
        raise EvidenceError(messages[v["state"]], 409)
    if v["state"] == "no_check":
        raise EvidenceError(no_check_text(name), 409)
    if v["state"] == "check_locked":
        raise EvidenceError(lock_text(name, v["lock"]), 409)
    return name, v


def open_check(evidence_id, owner):
    """The certificate check's questions (never the answers)."""
    from . import service
    item = service._own_evidence(evidence_id, owner)
    name, v = _checkable(item, owner)
    topics = scope_topics(item["skill_id"], v["check_stage"])
    linked = f" It covers the {v['check_stage']} level because the certificate is linked to a {v['check_stage']}-level course." \
        if item.get("resource_id") else " No course is linked to this certificate, so it covers Beginner topics only."
    return dict(evidence_id=evidence_id, skill_id=item["skill_id"], skill_name=name, stage=v["check_stage"],
                pass_mark=tutor.rules()["diagnostic_pass"], level_if_passed=v["level_if_passed"],
                topics=[dict(topic_id=t["id"], title=t["title"], stage=t["stage"]) for t in topics],
                questions=[tutor.public_question(q) for t in topics for q in t["diagnostic"]],
                reason=(f"Answer {v['questions']} questions on {_stages(v['check_stage'])} {name} topics. Pass with "
                        f"{tutor.rules()['diagnostic_pass']:.0%} or more and this certificate counts as level "
                        f"{v['level_if_passed']:g}/5.{linked} After a failed check, the system assigns lessons for the "
                        "topics you missed, and the check opens again only after you pass their quizzes."))


def _skill_level(analysis, skill_id):
    if not analysis:
        return None
    skill = next((s for s in analysis["skill_gaps"]["skills"] if s["skill_id"] == skill_id), None)
    return skill["current_level"] if skill else None


def submit_check(evidence_id, owner, answers):
    """Grade the certificate check, store the result, assign lessons after a failure (retry lock), and regenerate the
    roadmap. Returns the certificate as the student sees it, the regenerated analysis and the check result."""
    from . import service
    item = service._own_evidence(evidence_id, owner)
    name, v = _checkable(item, owner)
    cfg, now, sid = tutor.rules(), _now(), item["skill_id"]
    topics = scope_topics(sid, v["check_stage"])
    graded = tutor.grade([q for t in topics for q in t["diagnostic"]], answers)
    passed, correct, weak = tutor.decide_after_certificate_check(topics, graded, cfg)
    before = service.regenerate(owner)
    level = v["level_if_passed"] if passed else None
    repository.update_evidence(evidence_id, check_json=dict(
        result="passed" if passed else "failed", correct=graded["correct"], total=graded["total"],
        score=graded["score"], stage=v["check_stage"], level=level, checked_at=now, weak_topics=weak))

    # Topic progress: a failed check never lowers what lessons already showed (mastered topics stay mastered).
    progress = repository.topic_progress(owner, sid)
    by_id = {t["id"]: t for t in topics}
    for tid in weak:
        old = progress.get(tid) or {}
        if old.get("state") != "mastered":
            repository.save_topic_progress(owner, sid, tid, now, "needs_revision", attempts=old.get("attempts", 0),
                                           low_attempts=old.get("low_attempts", 0), best_score=old.get("best_score"),
                                           last_score=old.get("last_score"), missed=old.get("missed"),
                                           source="certificate", next_mode="foundation", avoid_lead=old.get("last_lead"))
    if passed:
        for tid in correct:                  # a passed check marks its fully correct topics as mastered
            old = progress.get(tid) or {}
            if old.get("state") != "mastered":
                repository.save_topic_progress(owner, sid, tid, now, "mastered", attempts=old.get("attempts", 0),
                                               low_attempts=old.get("low_attempts", 0), best_score=old.get("best_score"),
                                               last_score=old.get("last_score"), missed=old.get("missed"),
                                               source="certificate")
        repository.save_certificate_lock(owner, sid, {}, None, now)
    else:
        repository.save_certificate_lock(owner, sid, {tid: int((progress.get(tid) or {}).get("attempts") or 0)
                                                      for tid in weak}, now, now)
    states = tutor.topic_states(bank()[sid], repository.topic_progress(owner, sid), {"placed_stage": "Beginner"})
    demonstrated = tutor.demonstrated_level(bank()[sid], states, cfg)
    if demonstrated != (repository.skill_learning(owner).get(sid) or {}).get("demonstrated_level", 0):
        repository.save_skill_learning(owner, sid, now, demonstrated_level=demonstrated)

    after = service.regenerate(owner)
    weak_titles = [by_id[t]["title"] for t in weak]
    message = _result_message(name, passed, graded, v, level, weak_titles, before, after, sid)
    repository.add_learning_event(owner, sid, "certificate_check_passed" if passed else "certificate_check_failed",
                                  f"{name}: {message}", now)
    return {**service.public_evidence(repository.get_evidence(evidence_id)), "analysis": after,
            "check_result": dict(passed=passed, correct=graded["correct"], total=graded["total"], score=graded["score"],
                                 stage=v["check_stage"], level=level, message=message,
                                 assigned_lessons=weak_titles if not passed else [],
                                 revise=weak_titles if passed else [],
                                 # the answers are never shown: only which questions and ideas were missed
                                 results=[dict(id=r["id"], prompt=r["prompt"], concept=r["concept"], correct=r["correct"])
                                          for r in graded["results"]])}


def _result_message(name, passed, graded, v, level, weak_titles, before, after, sid):
    """What the certificate check changed and what it did not (shown to the student)."""
    score = f"{graded['correct']}/{graded['total']} correct"
    lvl_before, lvl_after = _skill_level(before, sid), _skill_level(after, sid)
    ready_before = (before or {}).get("readiness", {}).get("score")
    ready_after = (after or {}).get("readiness", {}).get("score")
    changes = []
    if lvl_before is not None and lvl_after is not None and lvl_after != lvl_before:
        changes.append(f"your {name} level went from {lvl_before}/5 to {lvl_after}/5")
    if ready_before is not None and ready_after is not None and round(ready_after) != round(ready_before):
        changes.append(f"your readiness score went from {ready_before:.0f} to {ready_after:.0f}")
    if passed:
        text = f"Certificate check passed ({score}). What changed: this certificate now counts as level {level:g}/5"
        text += ("; " + "; ".join(changes) + "." if changes else
                 f", but your {name} level was already at least that high, so the roadmap and readiness stay the same.")
        if weak_titles:
            text += f" You missed a question in {_quoted(weak_titles)}, so the system added a revision lesson for it."
        return text + (" What did not change: the certificate is still not verified. C4's own checks count at most 3/5; "
                       "Component 01 or a reviewer can confirm a higher level.")
    return (f"Certificate check not passed ({score}; the pass mark is {tutor.rules()['diagnostic_pass']:.0%}). What "
            f"changed: the system assigned the lessons for the topics you missed: {_quoted(weak_titles)}. The check "
            "opens again after you pass each of those lessons' quizzes. What did not change: this certificate does not "
            "count, so your roadmap and readiness stay the same.")
