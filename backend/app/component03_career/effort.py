"""Effort-aware plans: score gain per hour of learning, using Component 04's own hour rule.

Component 04 (learning roadmap) estimates learning time as
    hours = proficiency distance (0-1) x BASE_HOURS[stage of the skill]
with BASE_HOURS = Beginner 40, Intermediate 60, Advanced 80 hours, and each O*NET tool mapped to
one of its catalogue skills (inputs/_onet_tool_to_skill_mapping.csv + skills_catalog.csv).
Component 03 reads those files and that constant READ-ONLY, so both components give the same
hour figure. A tool Component 04 does not map gets no hour estimate (never a guess).

Each single skill change is re-scored with the saved model (as in the what-if insights) and
ranked by points gained per 10 hours, so quick wins and big wins can be told apart.
"""
import csv
from functools import lru_cache
from pathlib import Path

from . import insights
from .job_matching_training_output import inference

C04 = Path(__file__).resolve().parents[1] / "component04_roadmap"
INPUTS = C04 / "inputs"


@lru_cache(maxsize=1)
def c4_rules():
    """{normalised O*NET tool name: (C04 skill name, stage)} and the C04 BASE_HOURS table."""
    from ..component04_roadmap.c4_engine import BASE_HOURS        # read-only reuse of C04's constant
    with (INPUTS / "skills_catalog.csv").open(encoding="utf-8") as handle:
        stage = {row["skill_id"]: (row["skill_name"], row["skill_level"]) for row in csv.DictReader(handle)}
    mapping = {}
    with (INPUTS / "_onet_tool_to_skill_mapping.csv").open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["skill_id"] in stage:
                mapping.setdefault(inference.norm(row["onet_example"]), stage[row["skill_id"]])
    return mapping, dict(BASE_HOURS)


def hours_for(technology, from_level, to_level):
    """Component 04 hour estimate for raising `technology` between two 0-5 levels, or None."""
    mapping, base = c4_rules()
    found = mapping.get(inference.norm(technology)) or mapping.get(inference.tech_key(technology))
    if not found or to_level <= from_level:
        return None
    skill, stage = found
    return {"hours": round(max(4.0, (to_level - from_level) / 5 * base[stage]), 1), "c4_skill": skill, "stage": stage}


def compute_effort(soft_input, tech_input, result, target_code=None):
    session = insights._Session(soft_input, tech_input)
    code = target_code or result["best_job"]["onet_soc_code"]
    index = insights._job_index(code)
    _, raw, scores = session.score(session.levels)
    ranks = session.ranks(raw, scores)
    base_score, base_rank = round(float(scores[index]), 2), int(ranks[index])
    actions = insights._candidate_actions(session.levels, inference.jobs[index], 12, 8)
    rows = []
    for action in actions:
        moved = insights._evaluate(session, session.levels, action, index, base_score, base_rank)
        effort = hours_for(action["technology"], action["from_level"], action["to_level"])
        rows.append({**moved, "hours": effort["hours"] if effort else None,
                     "c4_skill": effort["c4_skill"] if effort else None, "stage": effort["stage"] if effort else None,
                     "gain_per_10h": round(moved["score_gain"] / effort["hours"] * 10, 3) if effort and moved["score_gain"] > 0 else None})
    estimated = sorted([r for r in rows if r["gain_per_10h"] is not None], key=lambda r: (-r["gain_per_10h"], r["technology"]))
    unestimated = sorted([r for r in rows if r["gain_per_10h"] is None and r["score_gain"] > 0], key=lambda r: -r["score_gain"])
    return {
        "job": inference.jobs[index]["title"], "code": code, "score": base_score, "rank": base_rank,
        "actions": estimated, "without_estimate": unestimated,
        "quick_win": estimated[0] if estimated else None,
        "big_win": max(estimated, key=lambda r: r["score_gain"]) if estimated else None,
        "hours_rule": "Component 04: hours = level distance / 5 x (Beginner 40, Intermediate 60, Advanced 80), minimum 4 h.",
        "meaning": ("Gains are re-scored model deltas for one skill change; hours are Component 04's estimates for its "
                    "mapped skill. Tools Component 04 does not map are listed without an hour estimate."),
    }
