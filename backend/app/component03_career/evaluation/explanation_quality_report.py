"""Batch evaluation of SHAP explanation quality (the numbers to report in the thesis).

Run from `backend/`:

    python -m app.component03_career.evaluation.explanation_quality_report --profiles 200 --out evaluation_run/explanations

Profiles: the real Component 1 assessment fixture plus N synthetic candidates. Each synthetic
candidate is built from a randomly chosen occupation: 3-8 of its tools at levels 1-5, 0-2
random "noise" tools from other occupations, and all 18 soft skills at levels 1-5. Synthetic
profiles test the EXPLANATION (fidelity to the model), not career validity.

For each profile the best job is explained and scored on: exactness (additivity error),
sparsity (features for 80% / 90% of SHAP mass, top-3 share), deletion faithfulness (SHAP order
vs random order) and ablation agreement (Spearman). A subset also gets explanation stability
under CV evidence uncertainty (insights.py). Writes results.json, per_profile.csv and summary.md.
"""
import argparse
import csv
import json
import time
from pathlib import Path

import numpy as np

from .. import explanation_quality as eq
from .. import insights
from ..job_matching_training_output import inference
from ..profile_adapter import adapt_technical_profile

FIXTURE = Path(__file__).resolve().parents[3] / "tests" / "component03_career" / "fixtures" / "component01_assessment.json"
METRICS = ["additivity_error", "features_for_80", "features_for_90", "top3_share", "deletion_drop_shap",
           "deletion_drop_random", "deletion_win_rate", "ablation_spearman"]


def synthetic_profile(rng, number):
    usable = [job for job in inference.jobs if sum(k in inference.IDF for k in job["tech"]) >= 3]
    source = usable[rng.integers(len(usable))]
    own = [k for k in source["tech"] if k in inference.IDF]
    picked = list(rng.choice(own, size=min(len(own), int(rng.integers(3, 9))), replace=False))
    pool = list(inference.IDF)
    picked += [pool[i] for i in rng.choice(len(pool), size=int(rng.integers(0, 3)), replace=False) if pool[i] not in picked]
    names = []
    for key in picked:
        name = insights._learn_name(key)
        if name and inference.tech_key(name) not in {inference.tech_key(n) for n, _ in names}:
            names.append((name, int(rng.integers(1, 6))))
    cid = f"synthetic_{number:04d}"
    tech = {"schema_version": "1.0", "candidate_id": cid, "technical_skills": [{"name": n, "level": l} for n, l in names]}
    soft = {"schema_version": "1.0", "candidate_id": cid,
            "soft_skills": [{"name": s, "level": int(rng.integers(1, 6))} for s in inference.SOFT_NAMES]}
    return soft, tech, source["title"]


def summarise(values):
    a = np.asarray(values, dtype=float)
    half = 1.96 * a.std(ddof=1) / np.sqrt(len(a)) if len(a) > 1 else 0.0
    return {"mean": float(f"{a.mean():.6g}"), "sd": float(f"{a.std(ddof=1):.6g}") if len(a) > 1 else 0.0,
            "ci95": [float(f"{a.mean() - half:.6g}"), float(f"{a.mean() + half:.6g}")],
            "median": round(float(np.median(a)), 4), "min": round(float(a.min()), 4), "max": round(float(a.max()), 4)}


def run(n_profiles=200, stability_profiles=40, seed=20261129):
    rng = np.random.default_rng(seed)
    quality_rng = np.random.default_rng(eq.SEED)
    profiles = []
    if FIXTURE.exists():
        assessment = json.loads(FIXTURE.read_text(encoding="utf-8-sig"))
        tech = adapt_technical_profile(assessment)
        soft = {"schema_version": "1.0", "candidate_id": tech["candidate_id"],
                "soft_skills": [{"name": s, "level": 3} for s in inference.SOFT_NAMES]}
        profiles.append(("fixture", soft, tech, None))
    for number in range(n_profiles):
        soft, tech, source = synthetic_profile(rng, number)
        profiles.append(("synthetic", soft, tech, source))

    rows, stability = [], []
    for position, (kind, soft, tech, source) in enumerate(profiles):
        result, _ = inference.recommend_jobs(soft, tech)
        session = insights._Session(soft, tech)
        matrix, _, _ = session.score(session.levels)
        metrics = eq.job_quality(matrix, insights._job_index(result["best_job"]["onet_soc_code"]), quality_rng)
        top5 = [result["best_job"]["job_title"], *[j["job_title"] for j in result["alternative_jobs"]]]
        row = {"candidate_id": tech["candidate_id"], "kind": kind, "best_job": top5[0],
               "source_occupation": source or "", "source_in_top5": (source in top5) if source else "",
               **{key: metrics[key] for key in METRICS}}
        if position < stability_profiles:
            _, stab = insights.uncertainty_and_stability(session, {}, result)
            row.update(top_factor_agreement=stab["top_factor_agreement"], mean_top3_overlap=stab["mean_top3_overlap"])
            stability.append(stab)
        rows.append(row)

    synthetic = [r for r in rows if r["kind"] == "synthetic"]
    summary = {key: summarise([r[key] for r in rows]) for key in METRICS}
    summary["top_factor_agreement"] = summarise([s["top_factor_agreement"] for s in stability])
    summary["mean_top3_overlap"] = summarise([s["mean_top3_overlap"] for s in stability])
    faithful = float(np.mean([r["deletion_drop_shap"] > r["deletion_drop_random"] for r in rows]))
    return {
        "profiles": len(rows), "synthetic_profiles": len(synthetic), "stability_profiles": len(stability),
        "seed": seed, "random_orders": eq.RANDOM_ORDERS, "deletion_k": eq.DELETION_K,
        "onet_version": inference.ONET_VERSION,
        "summary": summary,
        "share_profiles_shap_deletion_beats_random": round(faithful, 4),
        "sanity_source_occupation_in_top5": round(float(np.mean([r["source_in_top5"] for r in synthetic])), 4) if synthetic else None,
        "note": ("Synthetic profiles measure explanation fidelity to the prototype model, not career validity. "
                 "Stability uses the insights.py Monte Carlo with all CV skills at medium confidence."),
    }, rows


def write(report, rows, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    fields = sorted({key for row in rows for key in row}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
    with (out / "per_profile.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    s = report["summary"]
    def line(label, key, fmt="{:.3f}"):
        m = s[key]
        return f"| {label} | {fmt.format(m['mean'])} | {fmt.format(m['sd'])} | {fmt.format(m['ci95'][0])} to {fmt.format(m['ci95'][1])} |"
    text = "\n".join([
        "# SHAP explanation quality - Component 03",
        "",
        f"{report['profiles']} profiles (1 real CV fixture + {report['synthetic_profiles']} synthetic), O*NET {report['onet_version']}, "
        f"seed {report['seed']}. Stability on the first {report['stability_profiles']} profiles.",
        "",
        "| Metric | Mean | SD | 95% CI |",
        "|---|---|---|---|",
        line("Additivity error (points)", "additivity_error", "{:.2e}"),
        line("Features for 80% of SHAP mass (of 21)", "features_for_80", "{:.2f}"),
        line("Features for 90% of SHAP mass (of 21)", "features_for_90", "{:.2f}"),
        line("Top-3 share of SHAP mass", "top3_share"),
        line(f"Score drop, first {report['deletion_k']} deletions, SHAP order", "deletion_drop_shap", "{:.2f}"),
        line(f"Score drop, first {report['deletion_k']} deletions, random order", "deletion_drop_random", "{:.2f}"),
        line("Share of random orders beaten by SHAP order", "deletion_win_rate"),
        line("Spearman(SHAP, single-feature ablation)", "ablation_spearman"),
        line("Top-factor agreement under CV uncertainty", "top_factor_agreement"),
        line("Top-3 overlap (Jaccard) under CV uncertainty", "mean_top3_overlap"),
        "",
        f"SHAP-order deletion lowered the score faster than random deletion for "
        f"{report['share_profiles_shap_deletion_beats_random']:.1%} of profiles.",
        f"Sanity check: the synthetic profile's source occupation was in the top 5 for "
        f"{report['sanity_source_occupation_in_top5']:.1%} of synthetic profiles." if report["sanity_source_occupation_in_top5"] is not None else "",
        "",
        report["note"],
    ])
    (out / "summary.md").write_text(text + "\n", encoding="utf-8")
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--profiles", type=int, default=200)
    parser.add_argument("--stability-profiles", type=int, default=40)
    parser.add_argument("--seed", type=int, default=20261129)
    parser.add_argument("--out", default="evaluation_run/explanations")
    args = parser.parse_args()
    inference.load_saved_matcher(Path(inference.__file__).parent)
    started = time.time()
    report, rows = run(args.profiles, args.stability_profiles, args.seed)
    print(write(report, rows, args.out))
    print(f"\nWrote {args.out} in {time.time() - started:.0f}s")


if __name__ == "__main__":
    main()
