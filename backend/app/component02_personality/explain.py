"""Evidence behind each trait, traced to the student's own answers (FR-13, explainability NFR).

Every source's score is explained with exact additive (SHAP) contributions:

    Questionnaire  level = mean of keyed answers, so each statement adds  (keyed - average) / ((max - min) * n)
                   relative to the AVERAGE answer to that statement in the reference sample (norms.json,
                   the same people the questionnaire percentile uses). "Raises" therefore means "above
                   what most people answer", matching the percentile score shown to the student.
                   They sum to  level - average level.
    Scenarios      tendency = (sum of chosen weights - lowest) / (highest - lowest), so each scenario adds
                   (chosen weight - average option weight) / (highest - lowest)  relative to an average
                   choice (SHAP for an additive score with the options equally likely as background).
    Writing        SHAP of the text model (c2/explain_text.py), in log-odds, grouped into the answers the
                   words came from, the overall meaning (Sentence-BERT) and the writing style.

The sources use different units, so they are ranked together by IMPACT: an item's share of its own
source's total absolute effect, times that source's weight in the fused trait (from the fusion
confidences). Impact orders the evidence ("which answers moved the combined score most"); it is not
a precise quantity.
"""
from . import norms, psychometric, sjt

TRAITS = psychometric.TRAITS
TOP_EVIDENCE = 5
MIN_IMPACT = 0.005           # below this an item is too small to be worth showing


def questionnaire_effects(responses: dict[str, int], instrument: dict) -> dict[str, list[dict]]:
    lo, hi = instrument["scale"]["min"], instrument["scale"]["max"]
    labels = instrument["scale"]["labels"]
    average = norms.load_norms()["questionnaire"]["item_means"]
    n = {t: sum(i["trait"] == t for i in instrument["items"]) for t in TRAITS}
    out = {t: [] for t in TRAITS}
    for item in instrument["items"]:
        answer = responses[item["id"]]
        keyed = answer if item["key"] == 1 else lo + hi - answer
        out[item["trait"]].append({"id": item["id"], "text": item["text"], "answer": labels[answer - lo],
                                   "reverse_keyed": item["key"] == -1,
                                   "average": average[item["id"]],
                                   "effect": round((keyed - average[item["id"]]) / ((hi - lo) * n[item["trait"]]), 4)})
    return {t: sorted(v, key=lambda e: -abs(e["effect"])) for t, v in out.items()}


def sjt_effects(responses: dict[str, str], key: dict) -> dict[str, list[dict]]:
    ranges = sjt.trait_ranges(key)
    out = {t: [] for t in TRAITS}
    for s in key["scenarios"]:
        chosen = next(o for o in s["options"] if o["id"] == responses[s["id"]])
        for t in TRAITS:
            weights = [o["weights"].get(t, 0) for o in s["options"]]
            lo, hi, _ = ranges[t]
            if min(weights) == max(weights) or hi == lo:     # this scenario says nothing about the trait
                continue
            effect = (chosen["weights"].get(t, 0) - sum(weights) / len(weights)) / (hi - lo)
            out[t].append({"id": s["id"], "topic": s["topic"], "choice": chosen["id"],
                           "choice_text": chosen["text"], "effect": round(effect, 4)})
    return {t: sorted(v, key=lambda e: -abs(e["effect"])) for t, v in out.items()}


def source_shares(confidence: dict, trait: str) -> dict[str, float]:
    """Each source's weight in the fused trait, mirroring fusion.combine."""
    c_q = confidence.get("questionnaire", 0)
    c_s = confidence.get("situational_judgement", {}).get(trait, 0)
    c_x = confidence.get("text", 0)
    c_beh = min(1.0, c_s + c_x)
    total = c_q + c_beh
    if total == 0:
        return {"questionnaire": 0.0, "situational_judgement": 0.0, "text": 0.0}
    beh = c_beh / total
    return {"questionnaire": c_q / total,
            "situational_judgement": beh * c_s / (c_s + c_x) if c_s + c_x else 0.0,
            "text": beh * c_x / (c_s + c_x) if c_s + c_x else 0.0}


def _text_items(ex: dict) -> list[dict]:
    items = [{"source": "text", "kind": "answer", "answer_index": a["index"], "effect": a["effect"],
              "words": [w["word"] for w in a["words"] if (w["effect"] > 0) == (a["effect"] > 0)][:3]}
             for a in ex["answers"]]
    items.append({"source": "text", "kind": "meaning", "label": "The overall meaning of your writing",
                  "effect": ex["groups"]["meaning"]})
    items += [{"source": "text", "kind": "style", "label": s["label"], "effect": s["effect"]} for s in ex["style"]]
    return items


def _ranked(items: list[dict], share: float) -> list[dict]:
    total = sum(abs(i["effect"]) for i in items)
    if not total or not share:
        return []
    return [{**i, "direction": "raises" if i["effect"] > 0 else "lowers",
             "impact": round(share * abs(i["effect"]) / total, 4)} for i in items if i["effect"]]


def build(fused: dict, questionnaire=None, scenarios=None, text=None) -> dict:
    """Per trait: ranked top evidence across sources, plus each source's full breakdown.

    ``fused`` is fusion.combine's result; the others are the student's raw questionnaire answers,
    scenario choices and the text model's explanation (any may be None).
    """
    q = questionnaire_effects(questionnaire, psychometric.load_instrument()) if questionnaire else None
    s = sjt_effects(scenarios, sjt.load_key()) if scenarios else None
    out = {}
    for t in TRAITS:
        shares = source_shares(fused["confidence"], t)
        items = []
        if q:
            items += _ranked([{"source": "questionnaire", "kind": "statement", **e} for e in q[t]],
                             shares["questionnaire"])
        if s:
            items += _ranked([{"source": "situational_judgement", "kind": "scenario", **e} for e in s[t]],
                             shares["situational_judgement"])
        if text:
            items += _ranked(_text_items(text[t]), shares["text"])
        items.sort(key=lambda i: -i["impact"])
        # At least 3 pieces of evidence per trait (NFR), up to 5 when more are large enough to matter.
        top = items[:max(3, min(TOP_EVIDENCE, sum(i["impact"] >= MIN_IMPACT for i in items)))]
        out[t] = {
            "source_weights": {k: round(v, 3) for k, v in shares.items()},
            "top_evidence": top,
            "questionnaire": q[t][:TOP_EVIDENCE] if q else None,
            "scenarios": s[t] if s else None,
            "writing": text[t] if text else None,
        }
    return out
