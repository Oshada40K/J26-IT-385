"""Contrastive "Why not X?" explanations on top of the UNCHANGED exported matcher.

SHAP already says why the best job scored what it did. People more often ask a
contrastive question: "why Software Developers and not Data Scientists?". For one
model and one candidate, both SHAP explanations share the same baseline, so

    raw(best) - raw(other) = sum over features of (SHAP_best - SHAP_other)

exactly. Each feature's difference is therefore its exact share of the gap between
the two jobs; the code asserts that the shares add up to the gap.

It then answers "what would change it?": every single skill change that the
counterfactual module already evaluates (learn a missing in-demand tool of the chosen
job, or raise a matched skill by one level) is re-scored on all occupations, and a
short greedy path (up to PATH_STEPS changes) is searched that makes the chosen job
rank above the current best match. All numbers come from re-running the saved model.
"""
import numpy as np

from . import insights
from .explanation_text import _label
from .job_matching_training_output import inference

MIN_POINTS = 0.01        # differences smaller than this (in score points) are not shown
LEARN_OPTIONS = 8
IMPROVE_OPTIONS = 6
PATH_STEPS = 3


def job_index(code):
    """Index of an occupation by O*NET-SOC code, or None if it is not in the catalogue."""
    return next((i for i, job in enumerate(inference.jobs) if job["code"] == code), None)


def occupations():
    return [{"code": job["code"], "title": job["title"]} for job in inference.jobs]


def _factor(i):
    return {"feature": inference.FEATURE_NAMES[i], "meaning": inference.FEATURE_LABELS[i]}


def _state(session, levels, best_index, target_index):
    _, raw, scores = session.score(levels)
    ranks = session.ranks(raw, scores)
    return {"best_score": round(float(scores[best_index]), 2), "target_score": round(float(scores[target_index]), 2),
            "best_rank": int(ranks[best_index]), "target_rank": int(ranks[target_index])}


def _move(session, levels, action, best_index, target_index, before):
    after = _state(session, insights._apply(levels, action), best_index, target_index)
    return {
        "action": action["action"], "technology": action["technology"],
        "from_level": action["from_level"], "to_level": action["to_level"],
        "new_score": after["target_score"],
        "score_gain": round(after["target_score"] - before["target_score"], 2),
        "new_rank": after["target_rank"],
        "rank_change": before["target_rank"] - after["target_rank"],
        "new_gap": round(after["best_score"] - after["target_score"], 2),
        "overtakes_best": after["target_rank"] < after["best_rank"],
        "becomes_best": after["target_rank"] == 1,
    }


def _ranked(moves):
    return sorted(moves, key=lambda m: (not m["overtakes_best"], -m["score_gain"], m["technology"]))


def _path(session, best_index, target_index):
    """Greedy: at each step apply the single change that helps the chosen job most, until it passes the best job."""
    job = inference.jobs[target_index]
    current = dict(session.levels)
    steps = []
    for _ in range(PATH_STEPS):
        before = _state(session, current, best_index, target_index)
        if before["target_rank"] < before["best_rank"]:
            break
        options = insights._candidate_actions(current, job, LEARN_OPTIONS, IMPROVE_OPTIONS)
        if not options:
            break
        moves = [(_move(session, current, a, best_index, target_index, before), a) for a in options]
        step, action = min(moves, key=lambda pair: (not pair[0]["overtakes_best"], -pair[0]["score_gain"], pair[0]["technology"]))
        if step["score_gain"] <= 0 and not step["overtakes_best"]:
            break
        current = insights._apply(current, action)
        steps.append(step)
        if step["overtakes_best"]:
            break
    return {"steps": steps, "overtakes_best": bool(steps and steps[-1]["overtakes_best"])}


def compute_contrast(soft_input, tech_input, result, target_code):
    """Why the best job outranks `target_code`, per feature, and the smallest changes that would flip it."""
    session = insights._Session(soft_input, tech_input)
    best_index = job_index(result["best_job"]["onet_soc_code"])
    target_index = job_index(target_code)
    best_job, target_job = inference.jobs[best_index], inference.jobs[target_index]

    matrix, raw, scores = session.score(session.levels)
    ranks = session.ranks(raw, scores)
    sv = inference.explainer(matrix.iloc[[best_index, target_index]], check_additivity=True)
    values = np.asarray(sv.values, dtype=float)
    difference = values[0] - values[1]
    raw_gap = float(raw[best_index] - raw[target_index])
    # Same model, same candidate -> same baseline, so the per-feature differences add up to the gap exactly.
    np.testing.assert_allclose(float(sv.base_values[0]), float(sv.base_values[1]), atol=1e-6)
    np.testing.assert_allclose(difference.sum(), raw_gap, atol=1e-3)

    factors = [{
        "label": _label(_factor(i)),
        "feature": inference.FEATURE_NAMES[i],
        "best_points": round(float(values[0, i]), 2),
        "target_points": round(float(values[1, i]), 2),
        "difference": round(float(difference[i]), 2),
        "favours": "best" if difference[i] > 0 else "target",
        "best_value": round(float(matrix.iloc[best_index, i]), 3),
        "target_value": round(float(matrix.iloc[target_index, i]), 3),
    } for i in np.argsort(-np.abs(difference)) if abs(difference[i]) >= MIN_POINTS]

    levels = session.levels
    before = {"best_score": round(float(scores[best_index]), 2), "target_score": round(float(scores[target_index]), 2),
              "best_rank": int(ranks[best_index]), "target_rank": int(ranks[target_index])}
    options = insights._candidate_actions(levels, target_job, LEARN_OPTIONS, IMPROVE_OPTIONS)
    moves = _ranked([_move(session, levels, a, best_index, target_index, before) for a in options])

    def labels(keys):
        return sorted(target_job["tech"][k]["label"] for k in keys)

    have = {k for k, v in levels.items() if v > 0}
    target_tech, best_tech = set(target_job["tech"]), set(best_job["tech"])
    missing = [item["label"] for k, item in target_job["tech"].items() if item["in_demand"] and k not in have][:8]

    return {
        "best_job": best_job["title"], "best_code": best_job["code"],
        "target_job": target_job["title"], "target_code": target_job["code"],
        "best_score": before["best_score"], "target_score": before["target_score"],
        "target_rank": before["target_rank"],
        "score_gap": round(before["best_score"] - before["target_score"], 2),
        "raw_gap": round(raw_gap, 3),
        "scores_clipped": bool(raw[best_index] != scores[best_index] or raw[target_index] != scores[target_index]),
        "factors": factors,
        "skills": {
            "used_by_both": labels(have & target_tech & best_tech),
            "used_only_by_target": labels(have & (target_tech - best_tech)),
            "missing_in_demand_for_target": missing,
        },
        "moves": moves,
        "path": _path(session, best_index, target_index),
        "meaning": ("Exact SHAP difference between the two jobs on the same saved model: each factor's difference is its "
                    "share of the score gap, and the shares add up to the gap. Moves re-score every occupation after "
                    "one skill change. These describe the prototype model, not guaranteed career outcomes."),
    }
