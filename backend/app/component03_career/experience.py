"""Experience-based matching for CVs that name no software tools (e.g. a doctor's CV).

The XGBoost model scores careers from software tools, so a CV without tools cannot be scored by
it. Component 1 also records `career_evidence`: O*NET job titles found in the CV (weighted by the
section they appear in) and knowledge areas named in it. This module ranks every eligible
occupation with a small, fully transparent ADDITIVE score:

    score = 60 x title evidence  +  40 x knowledge fit          (0-100)

  title evidence  = the occupation's CV title weight / the strongest title weight (0-1);
                    0 for occupations whose title is not in the CV
  knowledge fit   = sum over the CV's knowledge areas of  share of that area in the CV
                    x O*NET importance of the area for the occupation (rescaled 1-5 -> 0-1)

Because the score is a plain sum, each factor's points ARE its exact contribution (the same
additivity SHAP gives the model), so the existing explanation, "Why not X?" and the factor chart
work unchanged. It is labelled everywhere as an evidence match, not the trained model, and the
tool-based analyses (what-if, sandbox, effort, confidence) are not offered in this mode.
"""
import numpy as np

from . import onet_fit
from .job_matching_training_output import inference

TITLE_POINTS = 60.0
KNOWLEDGE_POINTS = 40.0
MODEL_TYPE = "Experience-based evidence match (O*NET job titles and knowledge areas in the CV)"
SCORE_MEANING = ("Evidence match score 0-100 = 60 x job-title evidence + 40 x knowledge fit. Used because the CV names "
                 "no software tools the trained model can use; not a hiring probability.")
UNAVAILABLE = ("EXPERIENCE_MODE: This analysis needs software tools from your CV, and your CV was matched from your "
               "job titles and knowledge instead.")


def has_evidence(evidence):
    codes = {job["code"] for job in inference.jobs}
    return bool(evidence) and (any(o["code"] in codes for o in evidence.get("occupations", []))
                               or bool(evidence.get("knowledge_areas")))


def _vectors(evidence):
    d = onet_fit.data()
    index = {code: i for i, code in enumerate(d["codes"])}
    title = np.zeros(len(d["codes"]))
    matched = {}
    for item in evidence.get("occupations", []):
        if item["code"] in index:
            title[index[item["code"]]] = item["weight"]
            matched[item["code"]] = item
    if title.max() > 0:
        title = title / title.max()
    areas = [(a["area"], a["weight"]) for a in evidence.get("knowledge_areas", []) if a["area"] in d["areas"]]
    total = sum(w for _, w in areas) or 1.0
    shares = [(d["areas"].index(area), area, w / total) for area, w in areas]
    importance = (d["knowledge"] - 1) / 4                                  # n_jobs x 33, 0-1
    knowledge_parts = {area: KNOWLEDGE_POINTS * share * importance[:, col] for col, area, share in shares}
    return title, matched, knowledge_parts


def score_all(evidence):
    """Scores for all eligible occupations plus each one's additive factors."""
    title, matched, knowledge_parts = _vectors(evidence)
    title_points = TITLE_POINTS * title
    scores = title_points + sum(knowledge_parts.values(), np.zeros(len(title)))
    codes = np.asarray([job["code"] for job in inference.jobs])
    order = np.lexsort((codes, -scores))
    ranks = np.empty(len(order), dtype=int)
    ranks[order] = np.arange(1, len(order) + 1)
    return {"scores": scores, "ranks": ranks, "order": order, "title_points": title_points,
            "knowledge_parts": knowledge_parts, "matched": matched}


def factors_for(state, i):
    job = inference.jobs[i]
    out = []
    if state["title_points"][i] > 0:
        item = state["matched"][job["code"]]
        out.append({"feature": "evidence__job_title", "meaning": f"Job title in your CV: “{item['matched'][0]}”",
                    "feature_value": float(state["title_points"][i] / TITLE_POINTS), "shap_score_points": float(state["title_points"][i])})
    for area, points in state["knowledge_parts"].items():
        if points[i] > 0:
            out.append({"feature": f"evidence__knowledge__{area}", "meaning": f"Knowledge: {area}",
                        "feature_value": float(points[i]), "shap_score_points": float(points[i])})
    return sorted(out, key=lambda f: -f["shap_score_points"])


def _record(state, i, rank):
    job = inference.jobs[i]
    factors = factors_for(state, i)
    in_demand = [item["label"] for item in job["tech"].values() if item["in_demand"]][:8]
    reasons = [f"{f['meaning']} added {f['shap_score_points']:.2f} points." for f in factors[:3]]
    score = float(state["scores"][i])
    return {"rank": rank, "recommendation": "Best match" if rank == 1 else f"Alternative {rank - 1}",
            "onet_soc_code": job["code"], "job_title": job["title"], "match_score_0_to_100": round(score, 2),
            "raw_model_score": score, "direct_policy_score": round(score, 2), "score_was_clipped": False,
            "onet_url": "https://www.onetonline.org/link/summary/" + job["code"], "soft_evidence_importance_coverage": 0.0,
            "matched_technologies": [], "unobserved_in_demand_technology_examples": in_demand,
            "explanation": " ".join(reasons) or "No job-title or knowledge evidence for this career.",
            "shap_baseline": 0.0, "positive_shap_factors": factors[:5], "negative_shap_factors": [], "all_shap_factors": factors,
            "evidence_sentences": state["matched"].get(job["code"], {}).get("evidence", [])}


def recommend(candidate_id, evidence):
    state = score_all(evidence)
    top = [_record(state, int(i), rank) for rank, i in enumerate(state["order"][:5], start=1)]
    return {"candidate_id": candidate_id, "onet_version": inference.ONET_VERSION, "model_type": MODEL_TYPE,
            "score_meaning": SCORE_MEANING, "eligible_occupations": len(inference.jobs), "unrecognised_skills": [],
            "mapping_audit": [], "best_job": top[0], "alternative_jobs": top[1:], "mode": "experience",
            "evidence": {"occupations": [o for o in evidence.get("occupations", [])][:8],
                         "knowledge_areas": evidence.get("knowledge_areas", [])[:6]},
            "_state": state}


def _index(code):
    return next(i for i, job in enumerate(inference.jobs) if job["code"] == code)


def contrast(result, target_code):
    """Same response shape as contrast.compute_contrast, from the additive evidence score (exact)."""
    state = result["_state"]
    b, t = _index(result["best_job"]["onet_soc_code"]), _index(target_code)
    fb = {f["meaning"].split(":")[0] if f["feature"] == "evidence__job_title" else f["feature"]: f for f in factors_for(state, b)}
    ft = {f["meaning"].split(":")[0] if f["feature"] == "evidence__job_title" else f["feature"]: f for f in factors_for(state, t)}
    rows = []
    for key in sorted(set(fb) | set(ft)):
        pb = fb.get(key, {}).get("shap_score_points", 0.0)
        pt = ft.get(key, {}).get("shap_score_points", 0.0)
        if abs(pb - pt) < 0.01:
            continue
        label = (fb.get(key) or ft.get(key))["meaning"]
        rows.append({"label": label, "feature": key, "best_points": round(pb, 2), "target_points": round(pt, 2),
                     "difference": round(pb - pt, 2), "favours": "best" if pb > pt else "target",
                     "best_value": round(pb, 3), "target_value": round(pt, 3)})
    rows.sort(key=lambda r: -abs(r["difference"]))
    job = inference.jobs[t]
    gap = float(state["scores"][b] - state["scores"][t])
    return {"best_job": inference.jobs[b]["title"], "best_code": inference.jobs[b]["code"], "target_job": job["title"],
            "target_code": job["code"], "best_score": round(float(state["scores"][b]), 2),
            "target_score": round(float(state["scores"][t]), 2), "target_rank": int(state["ranks"][t]),
            "score_gap": round(gap, 2), "raw_gap": round(gap, 3), "scores_clipped": False, "factors": rows,
            "skills": {"used_by_both": [], "used_only_by_target": [],
                       "missing_in_demand_for_target": [i["label"] for i in job["tech"].values() if i["in_demand"]][:8]},
            "moves": [], "path": {"steps": [], "overtakes_best": False},
            "meaning": ("Exact difference of the additive evidence score (job titles and knowledge in your CV). Skill-change "
                        "moves need software tools from your CV, so none are computed in this mode.")}


def goal(result, target_code):
    state = result["_state"]
    t = _index(target_code)
    order = state["order"]
    leader = int(order[0] if order[0] != t else order[1])
    d = onet_fit.data()
    needed = np.argsort(-d["knowledge"][t])[:5]
    have = set(state["knowledge_parts"])
    gaps = [d["areas"][i] for i in needed if d["areas"][i] not in have]
    return {"target_job": inference.jobs[t]["title"], "target_code": target_code, "best_job": result["best_job"]["job_title"],
            "is_best": int(state["ranks"][t]) == 1,
            "start": {"score": round(float(state["scores"][t]), 2), "rank": int(state["ranks"][t]),
                      "leader": inference.jobs[leader]["title"],
                      "gap_to_top": round(max(float(state["scores"][leader] - state["scores"][t]), 0.0), 2)},
            "steps": [], "reaches_rank_1": int(state["ranks"][t]) == 1,
            "final": {"score": round(float(state["scores"][t]), 2), "rank": int(state["ranks"][t])}, "max_steps": 0,
            "note": (f"Your CV was matched from job titles and knowledge, so a skill-by-skill plan cannot be computed. "
                     f"Key knowledge for {inference.jobs[t]['title']} not shown in your CV: {', '.join(gaps) if gaps else 'none'}. "
                     f"See the Career map for stepping-stone careers."),
            "knowledge_gaps": gaps,
            "meaning": "Rank and gap use the evidence match score (job titles and knowledge in your CV)."}


def public(result):
    """Result without the internal scoring state (for JSON responses)."""
    return {k: v for k, v in result.items() if k != "_state"}
