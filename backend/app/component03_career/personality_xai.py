"""Personality XAI: how the student's Big Five traits (Component 2) moved their career scores (Component 03).

The chain explained is

    Big Five traits (C2) -> 18 O*NET soft skills (C2 mapping) -> 18 soft-alignment features -> XGBoost score

treated as ONE function f(traits) per career, with the CV (technology features) held fixed. Two
explanation methods are run on the same function and the same REFERENCE profile, so they can be
compared directly. The reference is the lowest-skill profile (every soft skill at level 1: traits
O, C, E, A = 0 and N = 1). A neutral profile (all traits 0.5) is NOT used: it already meets 93% of
the O*NET soft-skill requirements, and the model gives no extra credit above a requirement, so
almost every trait would show 0. Against the reference, each trait's value = the points of
soft-skill credit it earned for that career.

1. SHAP - exact Shapley values over the 5 traits. With 5 players there are only 2^5 = 32
   coalitions, so the values are computed exactly (no sampling): each trait's average marginal
   effect over all orders. They add up exactly to f(your traits) - f(reference).
2. LIME - the original interpretable-representation LIME (Ribeiro et al., 2016): binary vectors z
   are sampled (z_i = 1 keeps your trait, 0 replaces it with the reference), weighted by the
   exponential kernel on the cosine distance to "all your traits", and a weighted ridge linear
   surrogate is fitted. Its coefficients are the LIME contributions (same units as SHAP); the
   surrogate's weighted R^2 is its local fidelity. Repeated with several seeds for stability.

Agreement between the two (rank correlation, sign agreement, mean absolute difference) is reported
as an explanation-quality result. A third view splits the model's own SHAP value of each soft-skill
feature back onto the traits in proportion to the mapping (trait -> soft-skill flow).
"""
from itertools import combinations
from math import factorial

import numpy as np
import pandas as pd

from . import insights
from ..component02_personality import soft_skill_mapping
from .job_matching_training_output import inference

TRAITS = ["OPN", "CON", "EXT", "AGR", "NEU"]
TRAIT_NAMES = {"OPN": "Openness", "CON": "Conscientiousness", "EXT": "Extraversion", "AGR": "Agreeableness", "NEU": "Neuroticism"}
REFERENCE = {"OPN": 0.0, "CON": 0.0, "EXT": 0.0, "AGR": 0.0, "NEU": 1.0}   # every soft skill at level 1
LIME_SAMPLES = 1000
LIME_SEEDS = (11, 23, 47)
LIME_KERNEL_WIDTH = 0.25            # LIME kernel width on cosine distance for binary representations
LIME_RIDGE = 1e-3
REQUIRED = ("PERSONALITY_REQUIRED: Complete Personality analysis (Component 2) to see how your personality shaped "
            "your career matches.")


def _job_arrays():
    req = np.asarray([job["soft_level"] for job in inference.jobs], dtype=float)
    imp = np.asarray([job["soft_importance"] for job in inference.jobs], dtype=float)
    shares = imp / np.maximum(imp.sum(axis=1, keepdims=True), 1e-8)
    return req, shares


def soft_vector(traits):
    """Big Five -> the model's 18 soft-skill inputs (level/5), in the model's soft-skill order."""
    levels = {s["name"]: s["level"] for s in soft_skill_mapping.soft_skills(traits)}
    return np.asarray([levels[name] / 5.0 for name in inference.SOFT_NAMES])


class TraitScorer:
    """f(traits) -> raw model scores for chosen careers, CV technology features held fixed.

    Vectorised twin of the soft part of inference.pair_features (checked in the tests)."""

    def __init__(self, soft_input, tech_input, job_indices):
        session = insights._Session(soft_input, tech_input)
        tech = session.fast.tech_features(session.fast.vector(session.levels))
        self.jobs = np.asarray(job_indices)
        self.tech = tech[self.jobs].astype(np.float32)
        req, shares = _job_arrays()
        self.req, self.shares = req[self.jobs], shares[self.jobs]

    def features(self, trait_rows):
        trait_rows = np.atleast_2d(trait_rows)
        soft = np.asarray([soft_vector(dict(zip(TRAITS, row))) for row in trait_rows])      # n x 18
        align = np.minimum(soft[:, None, :] / np.maximum(self.req[None], 1e-6), 1.0)         # n x jobs x 18
        align = np.where(self.req[None] > 0, align, 0.0) * self.shares[None]
        n, j = len(trait_rows), len(self.jobs)
        block = np.concatenate([align.reshape(n * j, -1).astype(np.float32), np.tile(self.tech, (n, 1))], axis=1)
        return pd.DataFrame(block, columns=inference.FEATURE_NAMES)

    def __call__(self, trait_rows):
        n = len(np.atleast_2d(trait_rows))
        raw = np.asarray(inference.model.predict(self.features(trait_rows)), dtype=float)
        return raw.reshape(n, len(self.jobs))


def exact_shap(scorer, x, base):
    """Exact Shapley values of the 5 traits for every chosen career (2^5 coalition evaluations)."""
    d = len(x)
    coalitions = [frozenset(c) for size in range(d + 1) for c in combinations(range(d), size)]
    rows = np.asarray([[x[i] if i in c else base[i] for i in range(d)] for c in coalitions])
    values = dict(zip(coalitions, scorer(rows)))                        # coalition -> scores per job
    phi = np.zeros((len(scorer.jobs), d))
    for i in range(d):
        for c in coalitions:
            if i in c:
                continue
            weight = factorial(len(c)) * factorial(d - len(c) - 1) / factorial(d)
            phi[:, i] += weight * (values[c | {i}] - values[c])
    full, empty = values[frozenset(range(d))], values[frozenset()]
    return phi, full, empty


def lime(scorer, x, base, seed):
    """Interpretable-representation LIME: z in {0,1}^5 (1 = your trait, 0 = reference), cosine-distance kernel."""
    rng = np.random.default_rng(seed)
    d = len(x)
    z = np.vstack([np.ones(d), rng.integers(0, 2, size=(LIME_SAMPLES, d))]).astype(float)
    y = scorer(np.where(z == 1, x, base))                                 # samples x jobs
    norms = np.linalg.norm(z, axis=1)
    cosine = np.where(norms > 0, z.sum(axis=1) / (np.maximum(norms, 1e-12) * np.sqrt(d)), 0.0)
    w = np.exp(-((1 - cosine) ** 2) / LIME_KERNEL_WIDTH ** 2)
    X = np.hstack([np.ones((len(z), 1)), z])
    W = X * w[:, None]
    A = X.T @ W + LIME_RIDGE * np.diag([0.0] + [1.0] * d)
    coef = np.linalg.solve(A, W.T @ y)                                    # (1+d) x jobs
    pred = X @ coef
    mean = (w[:, None] * y).sum(axis=0) / w.sum()
    ss_res = (w[:, None] * (y - pred) ** 2).sum(axis=0)
    ss_tot = (w[:, None] * (y - mean) ** 2).sum(axis=0)
    r2 = np.where(ss_tot > 1e-12, 1 - ss_res / np.maximum(ss_tot, 1e-12), 1.0)
    return coef[1:].T, r2                                                 # jobs x d contributions


def _spearman(a, b):
    from .explanation_quality import spearman
    return spearman(a, b)


def soft_flow(soft_input, tech_input, job_index, traits):
    """Model SHAP of each soft-skill feature, split onto the traits in proportion to the mapping."""
    session = insights._Session(soft_input, tech_input)
    matrix, _, _ = session.score(session.levels)
    phi = np.asarray(inference.explainer(matrix.iloc[[job_index]]).values[0], dtype=float)[: len(inference.SOFT_NAMES)]
    values = {**{t: float(traits[t]) for t in ("OPN", "CON", "EXT", "AGR")}, "STA": 1.0 - float(traits["NEU"])}
    flow = []
    for k, name in enumerate(inference.SOFT_NAMES):
        weights = soft_skill_mapping.WEIGHTS[name]
        parts = {t: w * values[t] for t, w in weights.items()}
        total = sum(parts.values()) or 1.0
        row = {t: 0.0 for t in TRAITS}
        for t, part in parts.items():
            row["NEU" if t == "STA" else t] += phi[k] * part / total
        flow.append({"skill": name, "shap": round(float(phi[k]), 3), "by_trait": {t: round(v, 3) for t, v in row.items()}})
    return flow


def compute(soft_input, tech_input, result, override=None):
    traits = (soft_input or {}).get("traits")
    if not traits or (soft_input or {}).get("source") != "component02_assessment":
        return {"error": REQUIRED}
    own = {t: float(traits[t]) for t in TRAITS}
    used = {**own, **{t: float(v) for t, v in (override or {}).items() if t in TRAITS}}
    top = [result["best_job"], *result["alternative_jobs"]]
    indices = [insights._job_index(job["onet_soc_code"]) for job in top]
    scorer = TraitScorer(soft_input, tech_input, indices)
    x = np.asarray([used[t] for t in TRAITS])
    base = np.asarray([REFERENCE[t] for t in TRAITS])

    phi, full, empty = exact_shap(scorer, x, base)
    np.testing.assert_allclose(phi.sum(axis=1), full - empty, atol=1e-4)     # SHAP efficiency: exact additivity
    runs = [lime(scorer, x, base, seed) for seed in LIME_SEEDS]
    lime_contrib = np.mean([c for c, _ in runs], axis=0)
    lime_sd = np.std([c for c, _ in runs], axis=0)
    lime_r2 = np.mean([r for _, r in runs], axis=0)
    own_scores = scorer(np.asarray([[own[t] for t in TRAITS]]))[0]

    jobs = []
    for j, job in enumerate(top):
        agree = [np.sign(phi[j, i]) == np.sign(lime_contrib[j, i]) or (abs(phi[j, i]) < 0.01 and abs(lime_contrib[j, i]) < 0.01)
                 for i in range(len(TRAITS))]
        jobs.append({
            "ranking": job["rank"], "job": job["job_title"], "code": job["onet_soc_code"],
            "score": round(float(np.clip(full[j], 0, 100)), 2), "score_with_own_traits": round(float(np.clip(own_scores[j], 0, 100)), 2),
            "reference_score": round(float(np.clip(empty[j], 0, 100)), 2),
            "personality_effect": round(float(full[j] - empty[j]), 3),
            "traits": [{"trait": t, "name": TRAIT_NAMES[t], "value": round(used[t], 3),
                        "shap": round(float(phi[j, i]), 3), "lime": round(float(lime_contrib[j, i]), 3),
                        "lime_sd": round(float(lime_sd[j, i]), 3)} for i, t in enumerate(TRAITS)],
            "agreement": {"spearman": round(_spearman(phi[j], lime_contrib[j]), 3),
                          "sign_agreement": round(float(np.mean(agree)), 3),
                          "mean_abs_difference": round(float(np.mean(np.abs(phi[j] - lime_contrib[j]))), 3),
                          "lime_r2": round(float(lime_r2[j]), 3)},
        })
    return {
        "traits": [{"trait": t, "name": TRAIT_NAMES[t], "value": round(used[t], 3), "own": round(own[t], 3)} for t in TRAITS],
        "what_if": bool(override), "reference": REFERENCE, "jobs": jobs,
        "soft_flow": soft_flow(soft_input, tech_input, indices[0], used) if not override else None,
        "method": {
            "shap": "Exact Shapley values over the 5 traits (all 32 coalitions); they add up exactly to your score minus the reference-profile score.",
            "lime": f"LIME (interpretable binary representation): {LIME_SAMPLES} samples per run, exponential kernel on cosine distance (width {LIME_KERNEL_WIDTH}), weighted ridge surrogate; mean of {len(LIME_SEEDS)} seeds.",
            "reference": "Reference profile: every soft skill at level 1 (O, C, E, A = 0; N = 1). A neutral profile already meets 93% of O*NET soft-skill requirements, and the model gives no extra credit above a requirement.",
            "flow": "Model SHAP of each soft-skill feature, split onto the traits in proportion to the Big Five -> soft-skill mapping (an attribution of the chain, not a separate model).",
        },
        "meaning": ("Explains how many points of each career score your Big Five traits (Component 2) earned through soft skills, "
                    "with your CV skills held fixed. Soft skills are estimated from the traits."),
    }
