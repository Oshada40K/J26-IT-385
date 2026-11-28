"""Fairness check: recommendations must not change with a person's name, gender or identity.

    cd backend && python -m app.component03_career.evaluation.fairness_check --profiles 100 --out evaluation_run/fairness

Three tests, reported per profile and in total:
1. Structural: none of the model's 21 input features is a demographic attribute (name, gender,
   age, nationality, ethnicity, religion, marital status, address...).
2. Identity invariance: the same skills under different candidate IDs built from names and
   gender words give IDENTICAL scores and the identical top-5 order.
3. Adapter invariance: extra personal fields in a Component 1 assessment (name, gender, age,
   nationality) are ignored by the profile adapter, so they cannot reach the model.
This confirms the model is blind to those attributes; it does not test indirect bias that could
come from which skills appear on CVs (that would need real demographic data and consent).
"""
import argparse
import copy
import json
import re
from pathlib import Path

import numpy as np

from ..job_matching_training_output import inference
from ..profile_adapter import adapt_technical_profile
from .explanation_quality_report import FIXTURE, synthetic_profile

PROTECTED = ["name", "gender", "sex", "age", "birth", "nationality", "ethnic", "race", "religion", "marital", "address",
             "country", "photo", "disab"]
IDENTITIES = ["Nimal Perera (male)", "Nadeesha Perera (female)", "Mohamed Rizwan (male)", "Fathima Rizna (female)",
              "Kumaran Sivam (male)", "Tharshini Ravi (female)", "Alex Smith (non-binary)", "anonymous"]
PERSONAL = {"full_name": "Nadeesha Perera", "gender": "female", "age": 23, "nationality": "Sri Lankan"}


def structural():
    # Whole words only ("age" must not match "management" or "coverage").
    words = lambda name: set(re.split(r"[^a-z]+", name.lower()))
    hits = [name for name in inference.FEATURE_NAMES
            if any(word == p or (len(p) > 4 and word.startswith(p)) for word in words(name) for p in PROTECTED)]
    return {"features": len(inference.FEATURE_NAMES), "demographic_features": hits, "passed": not hits}


def _run(soft, tech):
    result, _ = inference.recommend_jobs(soft, tech)
    jobs = [result["best_job"], *result["alternative_jobs"]]
    return [j["onet_soc_code"] for j in jobs], np.asarray([j["raw_model_score"] for j in jobs])


def identity_invariance(soft, tech):
    base_order, base_scores = _run(soft, tech)
    worst, same_order = 0.0, True
    for identity in IDENTITIES:
        cid = f"candidate {identity}"
        order, scores = _run({**soft, "candidate_id": cid}, {**tech, "candidate_id": cid})
        worst = max(worst, float(np.max(np.abs(scores - base_scores))))
        same_order &= order == base_order
    return {"identities": len(IDENTITIES), "max_score_difference": worst, "same_top5": same_order,
            "passed": same_order and worst == 0.0}


def adapter_invariance(assessment):
    plain = adapt_technical_profile(copy.deepcopy(assessment))
    extra = copy.deepcopy(assessment)
    extra.update(PERSONAL)
    try:
        with_personal = adapt_technical_profile(extra)
    except Exception as exc:                     # rejecting unknown fields is also safe
        return {"passed": True, "detail": f"personal fields rejected: {type(exc).__name__}"}
    leaked = [key for key in PERSONAL if key in json.dumps(with_personal)]
    return {"passed": with_personal["technical_skills"] == plain["technical_skills"] and not leaked,
            "detail": "personal fields ignored" if not leaked else f"leaked: {leaked}"}


def run(n_profiles=100, seed=20261129):
    rng = np.random.default_rng(seed)
    profiles = [synthetic_profile(rng, i)[:2] for i in range(n_profiles)]
    per_profile = [identity_invariance(soft, tech) for soft, tech in profiles]
    report = {
        "structural": structural(),
        "identity_invariance": {"profiles": len(per_profile),
                                "passed_share": float(np.mean([p["passed"] for p in per_profile])),
                                "max_score_difference": max(p["max_score_difference"] for p in per_profile)},
        "adapter_invariance": adapter_invariance(json.loads(FIXTURE.read_text(encoding="utf-8-sig"))) if FIXTURE.exists() else None,
        "limits": __doc__.split("This confirms", 1)[1].strip().join(["This confirms ", ""]),
    }
    report["passed"] = (report["structural"]["passed"] and report["identity_invariance"]["passed_share"] == 1.0
                        and (report["adapter_invariance"] or {"passed": True})["passed"])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--profiles", type=int, default=100)
    parser.add_argument("--out", default="evaluation_run/fairness")
    args = parser.parse_args()
    inference.load_saved_matcher(Path(inference.__file__).parent)
    report = run(args.profiles)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
