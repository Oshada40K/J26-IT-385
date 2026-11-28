"""How good is the SHAP explanation? Quantitative checks on the UNCHANGED exported matcher.

Four metrics for one candidate and one job (all on the model's raw, unclipped score):

1. Exactness (additivity): |baseline + sum(SHAP) - model score|. TreeExplainer is exact for
   tree models, so this should be ~0; we measure it instead of assuming it.
2. Sparsity: how many of the 21 features are needed to cover 80% / 90% of the total
   absolute SHAP mass, and the share carried by the top 3. Fewer = easier to read.
3. Deletion faithfulness: replace features with a neutral reference value (the mean of that
   feature over all occupations for this candidate), most-positive SHAP feature first, and
   record how fast the score falls. A faithful explanation makes the score fall faster than
   deleting features in RANDOM order (averaged over RANDOM_ORDERS orders).
4. Ablation agreement: Spearman correlation between each feature's SHAP value and the score
   change when only that feature is replaced by the reference (1 = SHAP ranks the features
   exactly as single-feature ablation does).

Stability (5th metric) is computed in insights.py and reported next to these.
References: deletion curves (Petsiuk et al., 2018, RISE; Samek et al., 2017);
faithfulness correlation (Bhatt et al., 2020).
"""
import numpy as np

from . import insights
from .job_matching_training_output import inference

RANDOM_ORDERS = 30
DELETION_K = 5                 # summary uses the first five deletions
CURVE_POINTS = 10              # deletion curve length returned for plotting
SEED = 20261129


def _rank(values):
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(len(values))
    ranks[order] = np.arange(len(values))
    for value in np.unique(values):               # average ranks for ties
        mask = values == value
        ranks[mask] = ranks[mask].mean()
    return ranks


def spearman(a, b):
    a, b = _rank(np.asarray(a, float)), _rank(np.asarray(b, float))
    if a.std() == 0 or b.std() == 0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def _predict(rows):
    import pandas as pd
    return np.asarray(inference.model.predict(pd.DataFrame(rows, columns=inference.FEATURE_NAMES)), dtype=float)


def job_quality(matrix, index, rng):
    """All four metrics for one job row of a candidate's 889 x 21 feature matrix."""
    x = matrix.iloc[index].to_numpy(dtype=float)
    reference = matrix.to_numpy(dtype=float).mean(axis=0)
    sv = inference.explainer(matrix.iloc[[index]])
    phi = np.asarray(sv.values[0], dtype=float)
    base = float(np.asarray(sv.base_values).ravel()[0])
    n = len(phi)

    # Deletion curves (k = 0..n features replaced); SHAP order first, then random orders, in one batch.
    def curve_rows(order):
        rows, row = [x.copy()], x.copy()
        for i in order:
            row = row.copy()
            row[i] = reference[i]
            rows.append(row)
        return rows
    shap_order = list(np.argsort(-phi, kind="mergesort"))
    random_orders = [list(rng.permutation(n)) for _ in range(RANDOM_ORDERS)]
    ablation_rows = []
    for i in range(n):
        row = x.copy()
        row[i] = reference[i]
        ablation_rows.append(row)
    rows = curve_rows(shap_order) + [r for order in random_orders for r in curve_rows(order)] + ablation_rows
    predictions = _predict(np.asarray(rows))
    size = n + 1
    shap_curve = predictions[:size]
    random_curves = predictions[size:size * (RANDOM_ORDERS + 1)].reshape(RANDOM_ORDERS, size)
    ablation = predictions[size * (RANDOM_ORDERS + 1):]
    score = float(shap_curve[0])

    drop_shap = float(np.mean(score - shap_curve[1:DELETION_K + 1]))
    drop_random = float(np.mean(score - random_curves[:, 1:DELETION_K + 1]))
    wins = float(np.mean([np.mean(score - c[1:DELETION_K + 1]) < drop_shap for c in random_curves]))

    mass = np.sort(np.abs(phi))[::-1]
    share = np.cumsum(mass) / max(mass.sum(), 1e-12)
    return {
        "score": round(score, 3),
        "additivity_error": float(abs(base + phi.sum() - score)),
        "features": n,
        "features_for_80": int(np.searchsorted(share, 0.8) + 1),
        "features_for_90": int(np.searchsorted(share, 0.9) + 1),
        "top3_share": round(float(share[min(2, n - 1)]), 4),
        "deletion_drop_shap": round(drop_shap, 3),
        "deletion_drop_random": round(drop_random, 3),
        "deletion_win_rate": round(wins, 4),
        "deletion_curve_shap": [round(float(v), 3) for v in shap_curve[:CURVE_POINTS + 1]],
        "deletion_curve_random": [round(float(v), 3) for v in random_curves.mean(axis=0)[:CURVE_POINTS + 1]],
        "ablation_spearman": round(spearman(phi, score - ablation), 4),
    }


def compute_quality(soft_input, tech_input, result):
    """Metrics for the best job, plus the mean over the five recommended jobs."""
    session = insights._Session(soft_input, tech_input)
    matrix, _, _ = session.score(session.levels)
    rng = np.random.default_rng(SEED)
    top = [result["best_job"], *result["alternative_jobs"]]
    per_job = [job_quality(matrix, insights._job_index(job["onet_soc_code"]), rng) for job in top]
    keys = ["additivity_error", "features_for_80", "features_for_90", "top3_share", "deletion_drop_shap",
            "deletion_drop_random", "deletion_win_rate", "ablation_spearman"]
    return {
        "best": {"job": top[0]["job_title"], **per_job[0]},
        "top5_mean": {key: round(float(np.mean([m[key] for m in per_job])), 4) for key in keys},
        "random_orders": RANDOM_ORDERS, "deletion_k": DELETION_K,
        "reference": "mean feature value over all eligible occupations for this candidate",
        "meaning": ("Checks on the SHAP explanation itself: exactness (additivity), sparsity, deletion faithfulness "
                    "against random deletion, and agreement with single-feature ablation. They measure the explanation's "
                    "fidelity to the prototype model, not whether the career advice is correct."),
    }
