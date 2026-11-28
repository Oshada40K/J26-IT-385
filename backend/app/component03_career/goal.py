"""Dream-career goal mode on top of the UNCHANGED exported matcher.

The student names ANY occupation as a goal. We report how far it is from being the
best match (rank, score gap to the current #1) and search a short sequence of skill
changes that would make it rank #1, re-scoring all occupations with the saved model
after every step, so each projected score and rank is exact for the prototype model.

Search: greedy, up to MAX_STEPS changes. At each step every candidate change is tried
(learn a tool the goal job uses, in-demand tools first, at LEARN_LEVEL; or raise a skill
the goal job uses by one level) and the one that most increases the goal job's margin
over the current leader is applied. Greedy is not guaranteed to be the shortest path; it
is a transparent, reproducible heuristic, and the response says so.
"""
from . import insights
from .job_matching_training_output import inference

MAX_STEPS = 8
LEARN_OPTIONS = 12
IMPROVE_OPTIONS = 8


def _options(levels, job):
    """Single changes for the goal job: missing tools (in-demand first) and +1 on matched tools."""
    learn = []
    missing = [(k, item) for k, item in job["tech"].items() if levels.get(k, 0) == 0 and k in inference.IDF]
    # Suggest realistic, mainstream tools: in-demand ones first, and among those the ones used by the
    # most occupations (lowest IDF). Rare niche products are only offered when nothing in-demand is left.
    in_demand = [kv for kv in missing if kv[1]["in_demand"]]
    pool = in_demand if in_demand else missing
    pool.sort(key=lambda kv: (inference.IDF[kv[0]], kv[0]))
    for key, item in pool:
        if len(learn) >= LEARN_OPTIONS:
            break
        name = insights._learn_name(key)
        if name:
            learn.append({"action": "learn", "key": key, "technology": name, "in_demand": item["in_demand"],
                          "from_level": 0, "to_level": insights.LEARN_LEVEL})
    matched = sorted(((k, v) for k, v in levels.items() if k in job["tech"] and v < 5), key=lambda kv: (kv[1], kv[0]))
    improve = [{"action": "improve", "key": k, "technology": inference.TECH_LABELS.get(k, k),
                "in_demand": job["tech"][k]["in_demand"], "from_level": round(v, 2), "to_level": round(min(v + 1, 5), 2)}
               for k, v in matched[:IMPROVE_OPTIONS]]
    return learn + improve


def _state(session, levels, index):
    _, raw, scores = session.score(levels)
    ranks = session.ranks(raw, scores)
    order = ranks.argsort()                          # rank 1 first, exporter tie-breaking
    leader = int(order[0] if order[0] != index else order[1])
    return {"score": round(float(scores[index]), 2), "rank": int(ranks[index]),
            "leader": inference.jobs[leader]["title"], "leader_score": round(float(scores[leader]), 2),
            "margin": float(raw[index] - raw[leader])}


def compute_goal(soft_input, tech_input, result, target_code):
    session = insights._Session(soft_input, tech_input)
    index = next(i for i, job in enumerate(inference.jobs) if job["code"] == target_code)
    job = inference.jobs[index]
    levels = dict(session.levels)
    start = _state(session, levels, index)
    current, state, steps = levels, start, []
    while state["rank"] != 1 and len(steps) < MAX_STEPS:
        tried = []
        for option in _options(current, job):
            changed = insights._apply(current, option)
            tried.append((_state(session, changed, index), option, changed))
        if not tried:
            break
        after, option, changed = max(tried, key=lambda t: (t[0]["rank"] == 1, t[0]["margin"], t[1]["technology"]))
        if after["margin"] <= state["margin"] + 1e-6:
            break                                   # nothing helps any more
        steps.append({
            "action": option["action"], "technology": option["technology"], "in_demand": option["in_demand"],
            "from_level": option["from_level"], "to_level": option["to_level"],
            "new_score": after["score"], "score_gain": round(after["score"] - state["score"], 2),
            "new_rank": after["rank"], "rank_change": state["rank"] - after["rank"],
            "gap_to_top": round(max(after["leader_score"] - after["score"], 0.0), 2),
            "leader": after["leader"], "reaches_rank_1": after["rank"] == 1,
        })
        current, state = changed, after
    return {
        "target_job": job["title"], "target_code": job["code"],
        "best_job": result["best_job"]["job_title"],
        "is_best": start["rank"] == 1,
        "start": {"score": start["score"], "rank": start["rank"], "leader": start["leader"],
                  "gap_to_top": round(max(start["leader_score"] - start["score"], 0.0), 2)},
        "steps": steps,
        "reaches_rank_1": state["rank"] == 1,
        "final": {"score": state["score"], "rank": state["rank"]},
        "max_steps": MAX_STEPS,
        "meaning": ("Greedy search: each step applies the single skill change that most improves this job's lead over the "
                    "current #1, re-scoring all occupations with the saved model. It is a short, transparent plan, not "
                    "guaranteed to be the shortest, and it describes the prototype model, not guaranteed outcomes."),
    }
