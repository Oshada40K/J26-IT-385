"""Validate the Personality Consistency Score (PCS) with simulated socially desirable responding.

Proposal 3.5 (stage 3): "the consistency score needs to be predictably lower ... when the answers in
the questionnaire are shifted towards socially desirable values, while the behavioural responses are
held constant in controlled test cases". This script builds those test cases and runs them through
the REAL Component 2 code (questionnaire scoring + norms, scenario key, fusion, consistency).

Simulated participants
    * Questionnaire: real item-level answers of people from the IPIP-FFM data, taken as honest.
    * Scenario choices: each option's appeal = beta * (option weights . the person's scenario tendency),
      where the tendency correlates rho_sjt with the person's true trait (SJT-questionnaire correlations
      are small to moderate in the literature [4], [5]); one option is drawn per scenario (softmax).
    * Writing: the text-model percentile correlates rho_text with the true trait. rho_text per trait is
      derived from the model's measured out-of-fold accuracy on Essays (report.md): for a bivariate
      normal median split, accuracy = 1/2 + arcsin(rho)/pi, so rho = sin(pi * (accuracy - 1/2)).
Faking
    Every statement is moved towards the socially desirable answer (more open, conscientious,
    extraverted, agreeable; less neurotic) at four strengths, with the behaviour held constant.

    venv/Scripts/python.exe -m app.component02_personality.calibration.validate_consistency \
        --ipip "C:/Users/<you>/Downloads/archive/IPIP-FFM-data-8Nov2018/data-final.csv"
Writes consistency_validation.md and consistency_validation.png next to this file.
"""
import argparse
import math
import re
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, wilcoxon
from sklearn.metrics import roc_auc_score

from .. import fusion, psychometric, sjt

TRAITS = psychometric.TRAITS
NAMES = {"OPN": "Openness", "CON": "Conscientiousness", "EXT": "Extraversion", "AGR": "Agreeableness", "NEU": "Neuroticism"}
HERE = Path(__file__).parent
# level: (share of statements moved, steps moved towards the desirable answer)
LEVELS = {"honest": (0.0, 0), "mild": (0.5, 1), "moderate": (1.0, 1), "strong": (1.0, 2)}
LEVEL_TEXT = {"honest": "real answers, unchanged", "mild": "half of the statements moved 1 step",
              "moderate": "every statement moved 1 step", "strong": "every statement moved 2 steps"}
EXPECTED_DIRECTION = {t: "behaviour higher" if t == "NEU" else "self-report higher" for t in TRAITS}
TEXT_WORDS = 400                                   # 4 answers x ~100 words: full text confidence


def text_validity(report: Path = HERE / "report.md") -> dict[str, float]:
    """rho per trait from the text model's out-of-fold accuracy (median split of a bivariate normal)."""
    acc = {t: float(a) for t, a in re.findall(r"^\| (OPN|CON|EXT|AGR|NEU) \| ([0-9.]+) \|", report.read_text(encoding="utf-8"), re.M)}
    if set(acc) != set(TRAITS):
        raise ValueError(f"Could not read the five trait accuracies from {report}")
    return {t: math.sin(math.pi * (a - 0.5)) for t, a in acc.items()}


def fake(answers: dict[str, int], level: str, rng) -> dict[str, int]:
    """Move statements towards the socially desirable answer (raw 1-5 answers, keying respected)."""
    share, steps = LEVELS[level]
    instrument = psychometric.load_instrument()
    lo, hi = instrument["scale"]["min"], instrument["scale"]["max"]
    out = dict(answers)
    for item in instrument["items"]:
        if steps and rng.random() < share:
            desirable = item["key"] * (-1 if item["trait"] == "NEU" else 1)      # +1: agreeing is desirable
            out[item["id"]] = int(np.clip(out[item["id"]] + steps * desirable, lo, hi))
    return out


def simulate_behaviour(z: dict[str, float], rng, rho_sjt: float, rho_text: dict[str, float], beta: float):
    """Scenario choices and a text percentile for one person with true trait z-scores ``z``."""
    tendency = {t: rho_sjt * z[t] + math.sqrt(1 - rho_sjt ** 2) * rng.normal() for t in TRAITS}
    choices = {}
    for s in sjt.load_key()["scenarios"]:
        appeal = np.array([beta * sum(w * tendency[t] for t, w in o["weights"].items()) for o in s["options"]])
        p = np.exp(appeal - appeal.max())
        choices[s["id"]] = s["options"][rng.choice(len(p), p=p / p.sum())]["id"]
    text = {t: float(norm.cdf(rho_text[t] * z[t] + math.sqrt(1 - rho_text[t] ** 2) * rng.normal())) for t in TRAITS}
    return choices, text


def run(people: pd.DataFrame, seed: int = 42, rho_sjt: float = 0.35, beta: float = 1.5,
        rho_text: dict[str, float] | None = None, levels=tuple(LEVELS)) -> pd.DataFrame:
    """One row per (person, faking level). ``people`` has one column per item id (E1..O10), answers 1-5."""
    rng = np.random.default_rng(seed)
    rho_text = rho_text or text_validity()
    instrument, key = psychometric.load_instrument(), sjt.load_key()
    checks = {c["id"]: c["expected"] for c in instrument["attention_checks"]}
    rows = []
    for person, answers in enumerate(people.to_dict("records")):
        answers = {k: int(v) for k, v in answers.items()}
        honest = psychometric.score_responses({**answers, **checks}, instrument)
        z = {t: float(norm.ppf(np.clip(honest["percentiles"][t], 0.001, 0.999))) for t in TRAITS}
        choices, text_pct = simulate_behaviour(z, rng, rho_sjt, rho_text, beta)
        scenarios = sjt.score_responses(choices, key)
        text = {"traits": text_pct, "percentiles": text_pct, "word_count": TEXT_WORDS}
        for level in levels:                                     # the same behaviour at every level
            q = psychometric.score_responses({**fake(answers, level, rng), **checks}, instrument)
            c = fusion.combine(q, scenarios, text)["consistency"]
            row = {"person": person, "level": level, "pcs": c["score"], "band": c["band"]["label"],
                   "n_flagged": len(c["flagged_traits"]), "questionnaire_valid": q["valid"]}
            for t, p in c["per_trait"].items():
                row.update({f"{t}_q": p["questionnaire"], f"{t}_beh": p["behavioural"], f"{t}_div": p["divergence"],
                            f"{t}_flag": p["flagged"], f"{t}_dir": p["direction"]})
            rows.append(row)
    return pd.DataFrame(rows)


def summarise(results: pd.DataFrame) -> dict:
    honest = results[results.level == "honest"].set_index("person")
    out = {"levels": {}}
    for level, g in results.groupby("level", sort=False):
        g = g.set_index("person")
        row = {"mean": g.pcs.mean(), "ci": 1.96 * g.pcs.std(ddof=1) / math.sqrt(len(g)),
               "bands": g.band.value_counts(normalize=True).to_dict(), "mean_flags": g.n_flagged.mean(),
               "flag_rate": {t: g[f"{t}_flag"].mean() for t in TRAITS}}
        if level != "honest":
            diff = g.pcs - honest.pcs
            row["lower_than_honest"] = (diff < 0).mean()
            row["wilcoxon_p"] = wilcoxon(g.pcs, honest.pcs).pvalue
            row["auc"] = roc_auc_score(np.r_[np.zeros(len(honest)), np.ones(len(g))], -np.r_[honest.pcs, g.pcs])
            flagged = [(t, d) for t in TRAITS for f, d in zip(g[f"{t}_flag"], g[f"{t}_dir"]) if f]
            row["right_direction"] = np.mean([d == EXPECTED_DIRECTION[t] for t, d in flagged]) if flagged else float("nan")
        out["levels"][level] = row
    divergences = np.concatenate([honest[f"{t}_div"].to_numpy() for t in TRAITS])
    out["honest_threshold_10pct"] = float(np.quantile(divergences, 0.90))
    out["convergence"] = {t: float(np.corrcoef(honest[f"{t}_q"], honest[f"{t}_beh"])[0, 1]) for t in TRAITS}
    return out


def chart(results: pd.DataFrame, summary: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    blue, orange, ink, muted, grid = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": grid, "axes.labelcolor": ink, "xtick.color": muted,
                         "ytick.color": muted, "axes.spines.top": False, "axes.spines.right": False})
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), dpi=200, gridspec_kw={"width_ratios": [1, 1.15]})

    levels = list(summary["levels"])
    means = [summary["levels"][l]["mean"] for l in levels]
    cis = [summary["levels"][l]["ci"] for l in levels]
    for y, label in ((0.75, "High band"), (0.55, "Moderate band")):      # band edges, labelled outside the plot
        a.axhline(y, color=grid, lw=1, ls="--", zorder=0)
        a.text(1.01, y, f"{label}\nfrom {y}", transform=a.get_yaxis_transform(), color=muted, fontsize=8, va="center")
    a.plot(levels, means, color=blue, lw=2, zorder=2)
    a.errorbar(levels, means, yerr=cis, fmt="o", ms=7, color=blue, mec="white", mew=2, capsize=0, lw=2, zorder=3)
    for x, m in enumerate(means):
        a.annotate(f"{m:.2f}", (x, m), textcoords="offset points", xytext=(0, 10), ha="center", color=ink, fontsize=9)
    a.set_xlim(-0.3, len(levels) - 0.7)                                    # room for the outer points' labels
    a.set_ylim(0.4, 0.85)
    a.set_ylabel("Mean Personality Consistency Score")
    a.set_xlabel("Questionnaire faked towards desirable answers")
    a.set_title("A. The score falls as self-report is faked", loc="left", color=ink, fontsize=11, pad=16)
    a.grid(axis="y", color=grid, lw=0.6)

    honest = results[results.level == "honest"].pcs
    strong = results[results.level == "strong"].pcs
    bins = np.linspace(0.3, 1.0, 36)
    b.hist(honest, bins=bins, histtype="step", lw=2, color=blue, label="Honest")
    b.hist(strong, bins=bins, histtype="step", lw=2, color=orange, label="Strong faking")
    for x, label in ((0.55, "Moderate"), (0.75, "High")):                 # band edges, labelled above the plot
        b.axvline(x, color=grid, lw=1, ls="--", zorder=0)
        b.text(x, 1.01, label, transform=b.get_xaxis_transform(), color=muted, fontsize=8, ha="center")
    for values, label in ((honest, "Honest"), (strong, "Strong faking")):  # direct labels above each peak
        counts, edges = np.histogram(values, bins=bins)
        k = counts.argmax()
        b.annotate(label, ((edges[k] + edges[k + 1]) / 2, counts[k]), textcoords="offset points", xytext=(0, 6),
                   ha="center", color=ink, fontsize=9)
    b.set_ylim(0, b.get_ylim()[1] * 1.12)
    b.legend(frameon=False, loc="upper right", fontsize=8)
    b.set_xlabel("Personality Consistency Score (same people, same behaviour)")
    b.set_ylabel("Simulated participants")
    b.set_title(f"B. Honest vs strong faking (AUC {summary['levels']['strong']['auc']:.2f})", loc="left", color=ink, fontsize=11, pad=16)
    b.grid(axis="y", color=grid, lw=0.6)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def report(summary: dict, sensitivity: dict, n: int, args, rho_text: dict, path: Path) -> None:
    L = summary["levels"]
    pct = lambda x: f"{100 * x:.0f}%"
    level_rows = "\n".join(
        f"| {l} ({LEVEL_TEXT[l]}) | {r['mean']:.3f} ± {r['ci']:.3f} | {pct(r['bands'].get('High', 0))} / "
        f"{pct(r['bands'].get('Moderate', 0))} / {pct(r['bands'].get('Low', 0))} | {r['mean_flags']:.2f} | "
        + ("–" if l == "honest" else f"{pct(r['lower_than_honest'])} | {r['auc']:.2f} | {r['wilcoxon_p']:.1e} | {pct(r['right_direction'])}")
        + (" | – | – | – |" if l == "honest" else " |")
        for l, r in L.items())
    flag_rows = "\n".join(f"| {NAMES[t]} | {pct(L['honest']['flag_rate'][t])} | {pct(L['strong']['flag_rate'][t])} | "
                          f"{summary['convergence'][t]:.2f} | {rho_text[t]:.2f} |" for t in TRAITS)
    sens_rows = "\n".join(f"| {r:.2f} | {s['honest']:.3f} | {s['strong']:.3f} | {s['auc']:.2f} |" for r, s in sensitivity.items())
    threshold = fusion.load_config()["consistency"]["flag_divergence"]
    path.write_text(f"""# Personality Consistency Score: validation with simulated faking ({date.today().isoformat()})

Built by `validate_consistency.py` (proposal 3.5, stage 3). {n:,} simulated participants: real questionnaire answers
from the IPIP-FFM data (taken as honest), simulated scenario choices and writing scores, then the questionnaire
faked towards socially desirable answers at four strengths **while the behaviour stays the same**. Everything is
scored by the real Component 2 code (questionnaire + norms, scenario key, fusion {fusion.load_config()['version']}).

![PCS by faking level](consistency_validation.png)

## Main result

| Faking level | Mean PCS (95% CI) | Bands High / Moderate / Low | Flagged traits per person | Lower than own honest PCS | AUC vs honest | Wilcoxon p | Flags in the expected direction |
|---|---|---|---|---|---|---|---|
{level_rows}

* **Lower than own honest PCS**: share of people whose score fell when only their questionnaire was faked.
* **AUC**: how well the score separates faked from honest profiles (0.5 = chance, 1 = perfect).
* **Expected direction**: faked traits should read "self-report higher" (Neuroticism: "behaviour higher").

## Per trait

| Trait | Flagged (honest) | Flagged (strong faking) | Questionnaire–behaviour correlation (honest) | Text-model validity rho used |
|---|---|---|---|---|
{flag_rows}

## Flag threshold

The current threshold (`config/fusion.json`) flags a trait when the difference is at least **{threshold}**.
A threshold that flags only 10% of honest traits would be **{summary['honest_threshold_10pct']:.2f}**.
Honest people are flagged too because the behavioural measures are noisy (see the correlations above);
the threshold trades missed faking against false alarms and should be agreed with the supervisor.

## Sensitivity: how good must the scenarios be?

The scenario key is still a draft, so its validity is unknown. Results for other scenario validities (rho_sjt):

| rho_sjt | Mean PCS honest | Mean PCS strong faking | AUC strong vs honest |
|---|---|---|---|
{sens_rows}

## Settings and assumptions

* Seed {args.seed}; scenario validity rho_sjt = {args.rho_sjt} (main run); choice sharpness beta = {args.beta};
  {TEXT_WORDS} words of writing (full text confidence).
* Text-model validity per trait from its out-of-fold accuracy on Essays (`report.md`), rho = sin(pi(accuracy - 0.5)).
* The real questionnaire answers are treated as honest; some of those people may already have faked.
* People already at the top of the scale cannot be faked further (ceiling), which weakens the effect for them.
* This tests the mechanism, not real students: the real-data checks (questionnaire–behaviour correlations on the
  study sample, and expert ratings of flagged profiles) follow after data collection.
""", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ipip", type=Path, required=True, help="IPIP-FFM data-final.csv")
    ap.add_argument("--n", type=int, default=2000, help="simulated participants")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--rho-sjt", type=float, default=0.35, help="scenario validity in the main run")
    ap.add_argument("--beta", type=float, default=1.5, help="how strongly scenario choices follow the tendency")
    args = ap.parse_args()

    from .reliability import read_ipip
    people, _ = read_ipip(args.ipip)
    people = people.sample(args.n, random_state=args.seed)
    rho_text = text_validity()
    results = run(people, args.seed, args.rho_sjt, args.beta, rho_text)
    summary = summarise(results)
    sensitivity = {}
    for r in (0.2, 0.35, 0.5):
        res = results if r == args.rho_sjt else run(people, args.seed, r, args.beta, rho_text, levels=("honest", "strong"))
        h, s = res[res.level == "honest"].pcs, res[res.level == "strong"].pcs
        sensitivity[r] = {"honest": h.mean(), "strong": s.mean(),
                          "auc": roc_auc_score(np.r_[np.zeros(len(h)), np.ones(len(s))], -np.r_[h, s])}
    chart(results, summary, HERE / "consistency_validation.png")
    report(summary, sensitivity, len(people), args, rho_text, HERE / "consistency_validation.md")
    print(f"wrote {HERE / 'consistency_validation.md'} and consistency_validation.png")


if __name__ == "__main__":
    main()
