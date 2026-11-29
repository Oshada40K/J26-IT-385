"""Two extra, SEPARATE fit dimensions from O*NET 30.0 (never merged into the model score):

1. Personality-interest fit (RIASEC).
   Component 02 gives Big Five traits as P(high trait) in 0-1. Interests are ESTIMATED from them
   with the meta-analytic Big Five - RIASEC correlations of Larson, Rottinghaus & Borgen (2002,
   J. Vocational Behavior 61, 217-239); only the substantial correlations (|r| >= .19) are used.
   The estimate is compared with each occupation's O*NET interest profile (Pearson correlation
   of the six z-scored interests), shown as 0-100. It is labelled as an estimate: it is not a
   measured interest inventory such as the O*NET Interest Profiler.

2. Domain-knowledge fit.
   The student selects the knowledge areas they studied (O*NET's 33 areas, e.g. Medicine and
   Dentistry, Engineering and Technology, Law and Government). Each occupation's knowledge-fit
   is the mean O*NET importance (1-5, rescaled to 0-100) of those areas. This is what separates
   e.g. Family Medicine Physicians from nurses, which the tool-based model cannot.
"""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import insights
from .job_matching_training_output import inference

DATA = Path(__file__).parent / "onet_extra" / "onet_extra.json"
TRAITS = ["OPN", "CON", "EXT", "AGR", "NEU"]
# Larson et al. (2002) corrected correlations, |r| >= .19 only; rows = RIASEC, cols = TRAITS.
LARSON_2002 = {
    "Realistic":     {},
    "Investigative": {"OPN": 0.28},
    "Artistic":      {"OPN": 0.48},
    "Social":        {"EXT": 0.31, "AGR": 0.19, "OPN": 0.19},
    "Enterprising":  {"EXT": 0.41},
    "Conventional":  {"CON": 0.25},
}
TOP = 10


@lru_cache(maxsize=1)
def data():
    raw = json.loads(DATA.read_text(encoding="utf-8"))
    codes = [job["code"] for job in inference.jobs]
    interests = np.asarray([raw["interests"][c] for c in codes], dtype=float)
    knowledge = np.asarray([raw["knowledge"][c] for c in codes], dtype=float)
    z = (interests - interests.mean(axis=0)) / interests.std(axis=0)        # each RIASEC dimension across occupations
    return {"riasec": raw["riasec"], "areas": raw["knowledge_areas"], "interests": interests, "interest_z": z,
            "knowledge": knowledge, "codes": codes}


def _rows(scores, extra, n=TOP):
    order = np.argsort(-extra, kind="mergesort")[:n]
    return [{"job": inference.jobs[i]["title"], "code": inference.jobs[i]["code"], "fit": round(float(extra[i]), 1),
             "model_score": round(float(scores[i]), 2)} for i in order]


def _model_scores(soft_input, tech_input, result=None):
    if result and "_state" in result:              # experience mode: the evidence match score
        return result["_state"]["scores"], result["_state"]["ranks"]
    session = insights._Session(soft_input, tech_input)
    _, raw, scores = session.score(session.levels)
    return scores, session.ranks(raw, scores)


def interest_fit(soft_input, tech_input, result, traits):
    d = data()
    t = np.asarray([(float(traits[name]) - 0.5) * 2 for name in TRAITS])       # P(high) 0..1 -> -1..1
    estimate = np.asarray([sum(r * t[TRAITS.index(trait)] for trait, r in LARSON_2002[k].items()) for k in d["riasec"]])
    if not np.any(estimate):
        return {"error": "Your personality results are too neutral to estimate interests."}
    centred = estimate - estimate.mean()
    zc = d["interest_z"] - d["interest_z"].mean(axis=1, keepdims=True)
    corr = (zc @ centred) / (np.linalg.norm(zc, axis=1) * np.linalg.norm(centred) + 1e-12)
    fit = (corr + 1) * 50
    scores, ranks = _model_scores(soft_input, tech_input, result)
    top = [result["best_job"], *result["alternative_jobs"]]
    return {
        "riasec": d["riasec"], "estimated_profile": [round(float(v), 3) for v in estimate],
        "holland_code": "".join(d["riasec"][i][0] for i in np.argsort(-estimate)[:3]),
        "recommended": [{"job": j["job_title"], "ranking": j["rank"], "model_score": j["match_score_0_to_100"],
                         "fit": round(float(fit[insights._job_index(j["onet_soc_code"])]), 1),
                         "job_profile": [round(float(v), 2) for v in d["interests"][insights._job_index(j["onet_soc_code"])]]}
                        for j in top],
        "best_interest_fit": _rows(scores, fit),
        "source": "Big Five -> RIASEC correlations: Larson, Rottinghaus & Borgen (2002); occupation interests: O*NET 30.0.",
        "meaning": ("Interest fit is ESTIMATED from your personality results, not measured with an interest inventory. "
                    "It is a second, separate measure next to the skills-based model score."),
    }


def knowledge_fit(soft_input, tech_input, result, areas):
    d = data()
    chosen = [d["areas"].index(a) for a in areas if a in d["areas"]]
    if not chosen:
        return {"error": "Choose at least one knowledge area.", "areas": d["areas"]}
    fit = (d["knowledge"][:, chosen].mean(axis=1) - 1) / 4 * 100
    scores, ranks = _model_scores(soft_input, tech_input, result)
    top = [result["best_job"], *result["alternative_jobs"]]
    # Careers that need your knowledge most (top 5% knowledge-fit), ordered by your model score.
    cut = np.percentile(fit, 95)
    strong = np.where(fit >= cut)[0]
    combined = sorted(strong, key=lambda i: (-float(scores[i]), -float(fit[i])))[:TOP]
    return {
        "areas": d["areas"], "selected": [d["areas"][i] for i in chosen],
        "recommended": [{"job": j["job_title"], "ranking": j["rank"], "model_score": j["match_score_0_to_100"],
                         "fit": round(float(fit[insights._job_index(j["onet_soc_code"])]), 1)} for j in top],
        "best_knowledge_fit": _rows(scores, fit),
        "knowledge_and_skills": [{"job": inference.jobs[i]["title"], "code": inference.jobs[i]["code"],
                                  "fit": round(float(fit[i]), 1), "model_score": round(float(scores[i]), 2),
                                  "model_rank": int(ranks[i])} for i in combined],
        "meaning": ("Knowledge fit = mean O*NET importance of your chosen knowledge areas for each career (0-100). "
                    "It is separate from the skills-based model score; the last list shows careers that need your "
                    "knowledge most, ordered by your model score."),
    }


def knowledge_areas():
    return data()["areas"]
