"""One shared scale for the questionnaire and the text model: percentile against a reference sample.

The questionnaire gives a trait LEVEL and the text model a PROBABILITY that the trait is high, so the
raw numbers cannot be compared or averaged. Both are converted here to a percentile (0-1): 0.70 means
"higher than 70% of the reference group". The reference tables are in config/norms.json, built by
calibration/build_norms.py:

    questionnaire  ->  ~1M respondents of the Open-Source Psychometrics IPIP-FFM data (same 50 items)
    text model     ->  out-of-fold P(high) on the 2,467 Essays texts

The situational judgement scores have no reference sample yet (they need the collected student data),
so fusion uses their range-scaled tendency as it is.
"""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np

NORMS_PATH = Path(__file__).parent / "config" / "norms.json"


@lru_cache(maxsize=1)
def load_norms(path: Path = NORMS_PATH) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def questionnaire_percentile(trait: str, keyed_sum: int, n_items: int) -> float:
    """Percentile of a keyed item sum (e.g. 10-50 for ten 1-5 items) in the reference sample."""
    q = load_norms()["questionnaire"]
    if q["items_per_trait"][trait] != n_items:
        raise RuntimeError(f"norms.json expects {q['items_per_trait'][trait]} {trait} items, the instrument has "
                           f"{n_items}. Rebuild the norms with calibration/build_norms.py.")
    return q["percentile_by_keyed_sum"][trait][keyed_sum - q["min_keyed_sum"][trait]]


def text_percentile(trait: str, p_high: float) -> float:
    """Percentile of a text-model P(high) among the model's out-of-fold scores on Essays."""
    quantiles = load_norms()["text"]["quantiles"][trait]
    return round(float(np.interp(p_high, quantiles, np.linspace(0, 1, len(quantiles)))), 4)


def text_percentiles(p_high: dict[str, float]) -> dict[str, float]:
    return {t: text_percentile(t, p) for t, p in p_high.items()}
