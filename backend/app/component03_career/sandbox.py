"""Interactive skill sandbox: change several skill levels at once and re-rank all careers.

The student's recognised CV skills are the starting point. Any number of them can be set to a
new level (0 removes it) and new tools can be added by name. All 889 occupations are re-scored
with the saved model in one pass (the vectorised scorer from insights.py, checked against the
exporter in the test suite). Soft skills are unchanged. Nothing is saved.
"""
from . import insights, skill_resolver
from .job_matching_training_output import inference

TOP = 10
MAX_CHANGES = 40


def _key(name):
    key = inference.tech_key(name)
    if key in inference.IDF:
        return key
    resolved = skill_resolver.resolve(name)
    return resolved if resolved in inference.IDF else None


def _top(session, levels, n=TOP):
    _, raw, scores = session.score(levels)
    ranks = session.ranks(raw, scores)
    order = ranks.argsort()
    return {int(i): {"rank": int(ranks[i]), "score": round(float(scores[i]), 2)} for i in range(len(ranks))}, \
        [int(i) for i in order[:n]]


def compute_sandbox(soft_input, tech_input, changes):
    session = insights._Session(soft_input, tech_input)
    base_levels = dict(session.levels)
    levels, unknown, applied = dict(base_levels), [], []
    for change in changes[:MAX_CHANGES]:
        key = _key(change["name"])
        if key is None:
            unknown.append(change["name"])
            continue
        level = max(0.0, min(5.0, float(change["level"])))
        if level == 0:
            levels.pop(key, None)
        else:
            levels[key] = level
        applied.append({"name": inference.TECH_LABELS.get(key, key), "level": level})
    if not any(v > 0 for v in levels.values()):
        return {"error": "Keep at least one technical skill above level 0."}
    before, _ = _top(session, base_levels)
    after, top = _top(session, levels)
    return {
        "skills": sorted([{"name": inference.TECH_LABELS.get(k, k), "level": round(v, 2), "original": round(base_levels.get(k, 0.0), 2)}
                          for k, v in {**{k: 0.0 for k in base_levels}, **levels}.items()], key=lambda s: s["name"].lower()),
        "applied": applied, "unrecognised": unknown,
        "jobs": [{"rank": after[i]["rank"], "job": inference.jobs[i]["title"], "code": inference.jobs[i]["code"],
                  "score": after[i]["score"], "score_before": before[i]["score"],
                  "rank_before": before[i]["rank"], "rank_change": before[i]["rank"] - after[i]["rank"]} for i in top],
        "meaning": "All careers re-scored with the saved model after your changes. Soft skills are unchanged. Nothing is saved.",
    }
