"""Stage 2 of the validation (proposal 3.3 and 3.5): baselines and ablation.

Two parts, both run by the REAL Component 2 code (questionnaire scoring + norms, scenario key, fusion):

1. Writing-model ablation on the Essays data (real labels). 5-fold cross-validation over the same folds as
   ``build_norms.py``, with the deployed feature set, block weights and per-trait C, removing one block at a
   time (TF-IDF, Sentence-BERT, style/psycholinguistic features).

2. Fusion baselines and ablation on SIMULATED students with a known true personality. There is no ground truth
   for real students (the questionnaire is itself one of the sources), so the comparison is made where the
   truth is known by construction:
     * true trait z ~ multivariate normal, with the trait correlations of the IPIP-FFM data;
     * questionnaire answers from a one-factor model per trait, calibrated to the IPIP-FFM data (each item's
       answer distribution and loading; loadings scaled so the simulated Cronbach's alpha matches the real one);
     * scenario choices and writing scores as in ``validate_consistency.py`` (writing validity from the
       measured accuracy of each writing-model variant in part 1).
   Three answering conditions: honest; faked (every statement moved 1 step towards the desirable answer);
   careless (random answers, attention checks mostly failed).

   Systems (proposal 3.3): questionnaire only, behaviour only (scenarios + writing), simple average (no weights,
   no consistency) and the proposed confidence-weighted fusion; then the proposed fusion without each part.
   Metrics (proposal 3.4): macro F1 of high/low (true z > 0 vs score >= 0.5) and mean absolute error against the
   true percentile, with paired tests against the proposed fusion (bootstrap CI for F1, Wilcoxon for MAE).

    venv/Scripts/python.exe -m app.component02_personality.calibration.evaluate_fusion \
        --ipip "C:/Users/<you>/Downloads/archive/IPIP-FFM-data-8Nov2018/data-final.csv" \
        --essays "C:/Users/<you>/Downloads/essays.csv" --cache <folder of text_length_experiment.py>
Writes evaluation.md next to this file.
"""
import argparse
import hashlib
import json
import math
import warnings
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, wilcoxon
from sklearn.base import clone
from sklearn.decomposition import FactorAnalysis
from sklearn.model_selection import KFold

from .. import fusion, psychometric, sjt
from .build_norms import ESSAYS_LABEL, SEED, read_essays
from .validate_consistency import NAMES, TEXT_WORDS, fake, simulate_behaviour

TRAITS = psychometric.TRAITS
HERE = Path(__file__).parent
TEXT_VARIANTS = {"full": None, "no_tfidf": "tfidf", "no_sbert": "sbert", "no_style": "psy"}
VARIANT_TEXT = {"full": "Deployed model", "no_tfidf": "without TF-IDF", "no_sbert": "without Sentence-BERT",
                "no_style": "without style features"}
CONDITIONS = {"honest": "real-style answers, unchanged",
              "faked": "every statement moved 1 step towards the desirable answer",
              "careless": "random answers (attention checks mostly failed)"}
NEGLIGIBLE = 0.005                     # smaller gaps in F1 or MAE are reported as "tiny difference"
BASELINES = ["Questionnaire only", "Behaviour only", "Simple average", "Proposed fusion"]
ABLATIONS = ["without TF-IDF", "without Sentence-BERT", "without style features", "without scenarios",
             "without writing", "without confidence weighting"]


# ---------------------------------------------------------------- part 1: writing-model ablation (real data)
def macro_f1(y: np.ndarray, pred: np.ndarray) -> float:
    """Macro F1 for binary labels (same as sklearn's f1_score(average="macro"), vectorised)."""
    y, pred = np.asarray(y, bool), np.asarray(pred, bool)
    scores = []
    for a, b in ((y, pred), (~y, ~pred)):
        tp, fp, fn = np.sum(a & b), np.sum(~a & b), np.sum(a & ~b)
        scores.append(2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 1.0)
    return float(np.mean(scores))


def text_ablation(texts, labels, base_features, C, store, folds=5) -> dict:
    """Out-of-fold accuracy and macro F1 per writing-model variant and trait."""
    from ..c2.features import PSY_FEATURE_NAMES, psy_feature_dict, to_matrix
    from ..c2.text_model import make_classifier
    from .text_length_experiment import doc_vector

    psy_rows = {t: [psy_feature_dict(t)[k] for k in PSY_FEATURE_NAMES] for t in dict.fromkeys(texts)}
    vectors = {hashlib.md5(t.encode("utf-8")).hexdigest(): doc_vector(t, store) for t in dict.fromkeys(texts)}
    pred = {v: {t: np.zeros(len(texts), bool) for t in TRAITS} for v in TEXT_VARIANTS}
    for k, (tr, va) in enumerate(KFold(n_splits=folds, shuffle=True, random_state=SEED).split(texts), 1):
        train, val = [texts[i] for i in tr], [texts[i] for i in va]
        for variant, drop in TEXT_VARIANTS.items():
            features = clone(base_features)
            if drop:
                features.set_params(**{drop: "drop"})
            blocks = dict(features.transformer_list)
            if blocks["sbert"] != "drop":                       # embeddings from the window cache
                blocks["sbert"].cache_dir, blocks["sbert"]._cache = "", vectors
            if blocks["psy"] != "drop":                         # style features computed once
                blocks["psy"]._raw = lambda X: np.array([psy_rows[x] for x in X], dtype=np.float64)
            features.fit(train)
            X_tr, X_va = to_matrix(features.transform(train)), to_matrix(features.transform(val))
            for t in TRAITS:
                clf = make_classifier(C[t], SEED).fit(X_tr, labels[t][tr])
                pred[variant][t][va] = clf.predict(X_va) == 1
        print(f"writing ablation: fold {k}/{folds} done", flush=True)
    return {v: {t: {"accuracy": float(np.mean(pred[v][t] == labels[t].astype(bool))),
                    "macro_f1": macro_f1(labels[t], pred[v][t])} for t in TRAITS} for v in TEXT_VARIANTS}


def validity(accuracy: float) -> float:
    """Correlation with the true trait implied by a median-split accuracy (as in validate_consistency.py)."""
    return max(0.0, math.sin(math.pi * (accuracy - 0.5)))


# ---------------------------------------------------------------- part 2: simulated students
def calibrate(people: pd.DataFrame, seed: int = SEED, n_check: int = 4000) -> dict:
    """One-factor answer model per trait, fitted to real item-level answers (columns E1..O10, answers 1-5)."""
    from .reliability import keyed_items

    rng = np.random.default_rng(seed)
    params, means = {}, {}
    for t in TRAITS:
        X = keyed_items(people, t)
        means[t] = X.mean(axis=1)
        values = X.to_numpy()
        fa = FactorAnalysis(n_components=1, random_state=seed).fit((values - values.mean(0)) / values.std(0))
        lam = fa.components_[0] * np.sign(fa.components_[0].sum())
        lam = np.clip(lam, 0.05, 0.95)
        # thresholds reproduce each item's answer distribution: P(answer <= k) = Phi(threshold_k)
        cum = np.stack([(values <= k).mean(0) for k in range(1, 5)], axis=1)
        thresholds = norm.ppf(np.clip(cum, 1e-4, 1 - 1e-4))
        real_alpha = psychometric.cronbach_alpha(values)
        z = rng.normal(size=n_check)
        best = None
        for scale in np.arange(0.9, 1.61, 0.02):                # discrete answers lower alpha: scale up to match
            sim_alpha = psychometric.cronbach_alpha(_answers(z, np.clip(lam * scale, 0.05, 0.97), thresholds, rng))
            if best is None or abs(sim_alpha - real_alpha) < abs(best[1] - real_alpha):
                best = (scale, sim_alpha)
        params[t] = {"ids": list(X.columns), "loadings": np.clip(lam * best[0], 0.05, 0.97),
                     "thresholds": thresholds, "real_alpha": real_alpha, "sim_alpha": best[1]}
    corr = pd.DataFrame(means).corr().to_numpy()
    return {"traits": params, "trait_corr": corr}


def _answers(z: np.ndarray, loadings: np.ndarray, thresholds: np.ndarray, rng) -> np.ndarray:
    """Keyed 1-5 answers (people x items) for true trait values ``z``."""
    latent = z[:, None] * loadings + rng.normal(size=(len(z), len(loadings))) * np.sqrt(1 - loadings ** 2)
    return 1 + (latent[:, :, None] > thresholds[None]).sum(axis=2)


def simulate_people(model: dict, n: int, rng) -> tuple[np.ndarray, list[dict]]:
    """True z-scores (n x 5) and raw questionnaire answers (item id -> 1-5) for n simulated students."""
    instrument = psychometric.load_instrument()
    lo, hi = instrument["scale"]["min"], instrument["scale"]["max"]
    key = {i["id"]: i["key"] for i in instrument["items"]}
    z = rng.multivariate_normal(np.zeros(len(TRAITS)), model["trait_corr"], size=n)
    columns = {}
    for j, t in enumerate(TRAITS):
        p = model["traits"][t]
        keyed = _answers(z[:, j], p["loadings"], p["thresholds"], rng)
        for k, item in enumerate(p["ids"]):
            columns[item] = keyed[:, k] if key[item] == 1 else lo + hi - keyed[:, k]
    answers = [{item: int(columns[item][i]) for item in columns} for i in range(n)]
    return z, answers


def _vector(scores: dict) -> np.ndarray:
    return np.array([scores[t] for t in TRAITS], dtype=float)


def simulate(model: dict, n: int, rho_text: dict, seed: int = SEED, rho_sjt: float = 0.35, beta: float = 1.5,
             conditions=tuple(CONDITIONS)) -> dict:
    """Trait estimates of every system: {condition: {system: array n x 5}} plus the truth."""
    rng = np.random.default_rng(seed)
    instrument, key = psychometric.load_instrument(), sjt.load_key()
    checks = {c["id"]: c["expected"] for c in instrument["attention_checks"]}
    lo, hi = instrument["scale"]["min"], instrument["scale"]["max"]
    z, people = simulate_people(model, n, rng)
    out = {c: {} for c in conditions}
    for i, answers in enumerate(people):
        zi = dict(zip(TRAITS, z[i]))
        choices, _ = simulate_behaviour(zi, rng, rho_sjt, rho_text["full"], beta)
        scenarios = sjt.score_responses(choices, key)
        noise = rng.normal(size=len(TRAITS))
        writing = {}
        for variant, rho in rho_text.items():                    # same student, same noise: paired variants
            pct = {t: float(norm.cdf(rho[t] * zi[t] + math.sqrt(1 - rho[t] ** 2) * e)) for t, e in zip(TRAITS, noise)}
            writing[variant] = {"traits": pct, "percentiles": pct, "word_count": TEXT_WORDS}
        for condition in conditions:
            if condition == "honest":
                given = {**answers, **checks}
            elif condition == "faked":
                given = {**fake(answers, "moderate", rng), **checks}
            else:
                given = {k: int(rng.integers(lo, hi + 1)) for k in {**answers, **checks}}
            q = psychometric.score_responses(given, instrument)
            q_vec, sjt_vec, text_vec = (_vector(fusion.comparable(s)) for s in (q, scenarios, writing["full"]))
            estimates = {
                "Questionnaire only": q_vec,
                "Behaviour only": _vector(fusion.combine(None, scenarios, writing["full"])["traits"]),
                "Simple average": (q_vec + (sjt_vec + text_vec) / 2) / 2,
                "Proposed fusion": _vector(fusion.combine(q, scenarios, writing["full"])["traits"]),
                "without TF-IDF": _vector(fusion.combine(q, scenarios, writing["no_tfidf"])["traits"]),
                "without Sentence-BERT": _vector(fusion.combine(q, scenarios, writing["no_sbert"])["traits"]),
                "without style features": _vector(fusion.combine(q, scenarios, writing["no_style"])["traits"]),
                "without scenarios": _vector(fusion.combine(q, None, writing["full"])["traits"]),
                "without writing": _vector(fusion.combine(q, scenarios, None)["traits"]),
            }
            estimates["without confidence weighting"] = estimates["Simple average"]
            for system, v in estimates.items():
                out[condition].setdefault(system, np.zeros((n, len(TRAITS))))[i] = v
    return {"truth": z, "estimates": out}


def evaluate(sim: dict, n_boot: int = 1000, seed: int = SEED) -> dict:
    """Macro F1 and MAE per condition and system, with paired comparisons against the proposed fusion."""
    rng = np.random.default_rng(seed)
    z = sim["truth"]
    high, pct = z > 0, norm.cdf(z)
    n = len(z)
    boot = [rng.integers(0, n, n) for _ in range(n_boot)]
    f1 = lambda est, idx: np.mean([macro_f1(high[idx, j], est[idx, j] >= 0.5) for j in range(len(TRAITS))])
    results = {}
    for condition, systems in sim["estimates"].items():
        proposed = systems["Proposed fusion"]
        err_p = np.abs(proposed - pct).mean(axis=1)
        boot_p = np.array([f1(proposed, b) for b in boot])
        rows = {}
        for system, est in systems.items():
            err = np.abs(est - pct).mean(axis=1)
            row = {"macro_f1": f1(est, slice(None)), "mae": float(err.mean()),
                   "f1_by_trait": {t: macro_f1(high[:, j], est[:, j] >= 0.5) for j, t in enumerate(TRAITS)}}
            if system != "Proposed fusion" and not np.allclose(est, proposed):
                diff = boot_p - np.array([f1(est, b) for b in boot])        # proposed minus this system
                row.update({"f1_diff_ci": (float(np.quantile(diff, 0.025)), float(np.quantile(diff, 0.975))),
                            "mae_p": float(wilcoxon(err_p, err).pvalue)})
            rows[system] = row
        results[condition] = rows
    return results


# ---------------------------------------------------------------- report
def _judge(gain: float, significant: bool) -> str:
    """gain > 0: the fusion is better. With 2,000 students tiny gaps are 'significant', so size matters too."""
    if not significant:
        return "no clear difference"
    if abs(gain) < NEGLIGIBLE:
        return "tiny difference"
    return "fusion better" if gain > 0 else "fusion worse"


def _verdict(row: dict, proposed: dict) -> str:
    if "f1_diff_ci" not in row:
        return "–"
    lo, hi = row["f1_diff_ci"]
    f1 = _judge(proposed["macro_f1"] - row["macro_f1"], lo > 0 or hi < 0)
    mae = _judge(row["mae"] - proposed["mae"], row["mae_p"] < 0.05)
    return f"F1 and MAE: {f1}" if f1 == mae else f"F1: {f1}; MAE: {mae}"


def _table(rows: dict, systems: list[str]) -> str:
    proposed = rows["Proposed fusion"]
    lines = ["| System | Macro F1 | Fusion minus this (95% CI) | MAE | Wilcoxon p (MAE) | Verdict |", "|---|---|---|---|---|---|"]
    for s in systems:
        r = rows[s]
        ci = f"{r['f1_diff_ci'][0]:+.3f} to {r['f1_diff_ci'][1]:+.3f}" if "f1_diff_ci" in r else "–"
        p = "–" if "mae_p" not in r else "< 1e-300" if r["mae_p"] == 0 else f"{r['mae_p']:.1e}"
        name = f"**{s}**" if s == "Proposed fusion" else s
        lines.append(f"| {name} | {r['macro_f1']:.3f} | {ci} | {r['mae']:.3f} | {p} | {_verdict(r, proposed)} |")
    return "\n".join(lines)


def report(text: dict, model: dict, results: dict, sensitivity: dict, n: int, args, path: Path) -> None:
    full_f1 = np.mean([text["full"][t]["macro_f1"] for t in TRAITS])
    text_rows = "\n".join(
        f"| {VARIANT_TEXT[v]} | " + " | ".join(f"{text[v][t]['macro_f1']:.3f}" for t in TRAITS)
        + f" | **{np.mean([text[v][t]['macro_f1'] for t in TRAITS]):.3f}** | "
        + ("–" if v == "full" else f"{np.mean([text[v][t]['macro_f1'] for t in TRAITS]) - full_f1:+.3f}") + " |"
        for v in TEXT_VARIANTS)
    alpha_rows = "\n".join(f"| {NAMES[t]} | {p['real_alpha']:.3f} | {p['sim_alpha']:.3f} |" for t, p in model["traits"].items())
    sections = "\n\n".join(
        f"### {c.capitalize()} answering: {CONDITIONS[c]}\n\nBaselines (proposal 3.3)\n\n{_table(results[c], BASELINES)}"
        f"\n\nAblation: the proposed fusion without one part\n\n{_table(results[c], ['Proposed fusion'] + ABLATIONS)}"
        for c in results)
    trait_rows = "\n".join(
        f"| {NAMES[t]} | " + " | ".join(f"{results['honest'][s]['f1_by_trait'][t]:.3f}" for s in BASELINES) + " |"
        for t in TRAITS)
    sens_rows = "\n".join(
        f"| {r:.2f} | " + " | ".join(f"{s[c]['Questionnaire only']['macro_f1']:.3f} / {s[c]['Proposed fusion']['macro_f1']:.3f}"
                                     for c in CONDITIONS) + " |" for r, s in sensitivity.items())
    path.write_text(f"""# Baselines and ablation (proposal 3.5, stage 2) ({date.today().isoformat()})

Built by `evaluate_fusion.py`. Everything is scored by the real Component 2 code (questionnaire + norms, scenario
key {sjt.load_key().get('version', '')}, fusion {fusion.load_config()['version']}).

## 1. Writing model: removing one part at a time (real Essays data)

{args.essays_n:,} Essays, 5-fold cross-validation (same folds as `build_norms.py`), deployed block weights and
per-trait C. Macro F1:

| Writing model | {' | '.join(TRAITS)} | Mean | Change |
|---|---|---|---|---|---|---|---|
{text_rows}

## 2. Whole system on simulated students with a known true personality

{n:,} simulated students. Each has a true trait level; their questionnaire answers, scenario choices and writing
scores are generated from it (see "How the students are simulated"). Each system's estimate is compared with the
truth: **macro F1** of high/low (estimate at least 0.5 vs true level above average) and **MAE** (mean absolute
difference from the true percentile, 0-1; lower is better). "Fusion minus this" is the proposed fusion's macro F1
minus this system's, with a 95% paired bootstrap interval: an interval above 0 means the fusion is better.
"Without confidence weighting" is the same calculation as the simple average. With 2,000 students even very small
gaps are statistically significant, so a significant gap below {NEGLIGIBLE} is reported as a "tiny difference".

{sections}

### Per trait (honest answering, macro F1)

| Trait | {' | '.join(BASELINES)} |
|---|---|---|---|---|
{trait_rows}

### Sensitivity: how good must the scenarios be?

The scenario key is still a draft, so its validity (rho_sjt, correlation of the scenario tendency with the true
trait) is unknown. Macro F1 as questionnaire only / proposed fusion:

| rho_sjt | {' | '.join(c.capitalize() for c in CONDITIONS)} |
|---|---|---|---|
{sens_rows}

## How the students are simulated

* **True personality**: five correlated z-scores with the trait correlations of the IPIP-FFM data.
* **Questionnaire**: a one-factor model per trait fitted to {args.ipip_n:,} real IPIP-FFM respondents: every
  statement keeps its real answer distribution and its loading, scaled so the simulated Cronbach's alpha matches
  the real one:

  | Trait | Real alpha | Simulated alpha |
  |---|---|---|
{chr(10).join('  ' + line for line in alpha_rows.splitlines())}

* **Scenarios**: tendency = rho_sjt x true trait + noise (rho_sjt = {args.rho_sjt}), one option drawn per scenario
  with choice sharpness beta = {args.beta} (as in `validate_consistency.py`).
* **Writing**: percentile = Phi(rho x true trait + noise), {TEXT_WORDS} words. rho per trait and per writing-model
  variant comes from that variant's accuracy in part 1: rho = sin(pi(accuracy - 0.5)).
* **Faked**: every statement moved 1 step towards the socially desirable answer; **careless**: every statement and
  attention check answered at random.
* Seed {args.seed}; {args.boot} bootstrap resamples.

## Limitations

* The truth is simulated, so this tests the mechanism under stated assumptions, not real students. Real students
  have no ground truth; on the study data the same systems can be compared for agreement and for the expert-rated
  consistency cases (stage 3).
* The questionnaire is simulated as a clean measure of the true trait, so on honest answers it is close to the
  truth by design; behavioural evidence can only add value where the self-report is distorted (faking, careless
  answering) or when the behavioural measures are strong.
* Writing validity comes from Essays (stream-of-consciousness writing by US students), not from the students' own
  answers to the four prompts.
""", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ipip", type=Path, required=True, help="IPIP-FFM data-final.csv")
    ap.add_argument("--essays", type=Path, required=True, help="essays.csv")
    ap.add_argument("--cache", type=Path, required=True, help="Sentence-BERT window cache (text_length_experiment.py)")
    ap.add_argument("--n", type=int, default=2000, help="simulated students")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--rho-sjt", type=float, default=0.35)
    ap.add_argument("--beta", type=float, default=1.5)
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--out", type=Path, default=HERE / "evaluation.md")
    ap.add_argument("--refresh-text", action="store_true", help="re-run the writing-model ablation even if saved")
    args = ap.parse_args()
    warnings.filterwarnings("ignore", category=UserWarning)

    from .. import text_trait
    from .reliability import read_ipip
    from .text_length_experiment import encode_windows

    deployed = text_trait.get_predictor().model
    df = read_essays(args.essays)
    texts = df["TEXT"].astype(str).tolist()
    labels = {t: (df[ESSAYS_LABEL[t]].astype(str).str.lower() == "y").astype(int).to_numpy() for t in TRAITS}
    store = encode_windows(texts, dict(deployed.features.transformer_list)["sbert"]._get_model(), args.cache)
    saved = args.cache / "text_ablation.json"          # the slow part (~25 min); reused unless --refresh-text
    tag = {"model": deployed.metadata.get("candidate", "text model"), "n": len(texts),
           "C": {t: deployed.classifiers[t].C for t in TRAITS}}
    if saved.exists() and not args.refresh_text and json.loads(saved.read_text())["tag"] == tag:
        text = json.loads(saved.read_text())["results"]
        print(f"writing ablation: reusing {saved}", flush=True)
    else:
        text = text_ablation(texts, labels, deployed.features, tag["C"], store)
        saved.write_text(json.dumps({"tag": tag, "results": text}, indent=1))
    for v in TEXT_VARIANTS:
        print(f"  {VARIANT_TEXT[v]}: mean macro F1 {np.mean([text[v][t]['macro_f1'] for t in TRAITS]):.3f}", flush=True)
    rho_text = {v: {t: validity(text[v][t]["accuracy"]) for t in TRAITS} for v in TEXT_VARIANTS}

    people, _ = read_ipip(args.ipip)
    model = calibrate(people.sample(min(len(people), 20000), random_state=args.seed))
    results = evaluate(simulate(model, args.n, rho_text, args.seed, args.rho_sjt, args.beta), args.boot, args.seed)
    print("main simulation done", flush=True)
    sensitivity = {}
    for r in (0.2, 0.35, 0.5, 0.7):
        sensitivity[r] = results if r == args.rho_sjt else evaluate(
            simulate(model, args.n, rho_text, args.seed, r, args.beta), n_boot=1, seed=args.seed)
    args.essays_n, args.ipip_n = len(texts), min(len(people), 20000)
    report(text, model, results, sensitivity, args.n, args, args.out)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
