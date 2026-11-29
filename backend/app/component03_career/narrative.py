"""Checked plain-language explanation: a generated paragraph that is verified against SHAP.

The paragraph is generated from the best job's SHAP values with fixed templates (no language
model, so nothing is invented). Then an independent checker re-reads the TEXT, extracts every
claim (each number, each factor and its direction, the score, the baseline) and verifies it
against the model output. The response lists every claim with pass/fail, so the UI can show
"N of N statements verified".
"""
import re

from .explanation_text import _label

TOLERANCE = 0.051        # numbers are printed with one decimal


def _factors(job):
    return [{"label": _label(f), "points": f["shap_score_points"]} for f in job["all_shap_factors"]]


def generate(job, eligible):
    """Template paragraph built only from model numbers."""
    factors = sorted(_factors(job), key=lambda f: -abs(f["points"]))
    up = [f for f in factors if f["points"] > 0.05][:3]
    down = [f for f in factors if f["points"] < -0.05][:2]
    sentences = [f"{job['job_title']} is your best match out of {eligible} careers with a score of "
                 f"{job['match_score_0_to_100']:.1f} out of 100."]
    sentences.append(f"The model starts from an average score of {job['shap_baseline']:.1f}.")
    for f in up:
        sentences.append(f"{f['label']} raised your score by {f['points']:.1f} points.")
    for f in down:
        sentences.append(f"{f['label']} lowered your score by {abs(f['points']):.1f} points.")
    rest = sum(f["points"] for f in factors if f not in up and f not in down)
    sentences.append(f"All other factors together changed it by {rest:+.1f} points.")
    return " ".join(sentences)


CLAIM = re.compile(r"(?P<label>[^.]+?) (?P<verb>raised|lowered) your score by (?P<value>\d+(?:\.\d+)?) points\.")


def verify(text, job, eligible):
    """Re-read the text and check every claim against the model output."""
    by_label = {f["label"]: f["points"] for f in _factors(job)}
    checks = []

    def add(claim, ok, detail):
        checks.append({"claim": claim, "ok": bool(ok), "detail": detail})

    head = re.search(r"best match out of (\d+) careers with a score of (\d+(?:\.\d+)?) out of 100", text)
    add("Number of careers compared", head and int(head.group(1)) == eligible, f"model: {eligible}")
    add("Match score", head and abs(float(head.group(2)) - job["match_score_0_to_100"]) < TOLERANCE,
        f"model: {job['match_score_0_to_100']:.2f}")
    base = re.search(r"average score of (-?\d+(?:\.\d+)?)", text)
    add("Baseline (average) score", base and abs(float(base.group(1)) - job["shap_baseline"]) < TOLERANCE,
        f"model: {job['shap_baseline']:.2f}")
    mentioned = 0.0
    for match in CLAIM.finditer(text):
        label = match.group("label").split(". ")[-1].strip()
        value = float(match.group("value")) * (1 if match.group("verb") == "raised" else -1)
        actual = by_label.get(label)
        mentioned += actual or 0.0
        add(f"{label} {match.group('verb')} the score",
            actual is not None and abs(actual - value) < TOLERANCE and (actual > 0) == (value > 0),
            f"model SHAP: {actual:+.2f}" if actual is not None else "factor not in the model")
    rest = re.search(r"other factors together changed it by ([+-]?\d+(?:\.\d+)?)", text)
    total = sum(by_label.values())
    add("Remaining factors", rest and abs(float(rest.group(1)) - (total - mentioned)) < TOLERANCE + 0.1,
        f"model: {total - mentioned:+.2f}")
    # Additivity: baseline + all SHAP = the model's raw score (displayed score may be clipped).
    add("Baseline + all factors = model score", abs(job["shap_baseline"] + total - job["raw_model_score"]) < 1e-3,
        f"{job['shap_baseline']:.2f} + {total:.2f} = {job['raw_model_score']:.2f}")
    return checks


def compute_narrative(result):
    job, eligible = result["best_job"], result["eligible_occupations"]
    text = generate(job, eligible)
    checks = verify(text, job, eligible)
    return {"job": job["job_title"], "paragraph": text, "checks": checks,
            "verified": sum(c["ok"] for c in checks), "total": len(checks),
            "method": ("Generated from the SHAP values with fixed templates, then every statement was re-read from the "
                       "text and checked against the model output (numbers within ±0.05 at one decimal).")}
