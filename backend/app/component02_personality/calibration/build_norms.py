"""Build config/norms.json: reference distributions that put the questionnaire and the text model on ONE scale.

Why: the questionnaire gives a trait LEVEL (position between the lowest and highest possible answer)
and the text model gives a PROBABILITY that the trait is high. They are different kinds of number, so
|level - probability| is not a meaningful divergence. Converting each to a percentile against a large
reference sample makes 0.70 mean "higher than 70% of the reference group" for both sources.

    questionnaire  ->  Open-Source Psychometrics Project IPIP-FFM data (same 50 items, same order)
    text model     ->  out-of-fold P(high) on the Essays dataset (5-fold, same features and C as the
                       deployed model), so the reference reflects how the model scores UNSEEN text

Also writes calibration/report.md with the out-of-fold accuracy and macro F1 of the text model.

Run from the backend folder (takes several minutes: Sentence-BERT encodes every essay once, on CPU):
    venv/Scripts/python.exe -m app.component02_personality.calibration.build_norms \
        --ipip  "C:/Users/<you>/Downloads/archive/IPIP-FFM-data-8Nov2018/data-final.csv" \
        --essays "C:/Users/<you>/Downloads/essays.csv" --cache <folder for embedding cache>
"""
import argparse
import json
import warnings
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import KFold

from .. import psychometric
from ..c2.features import to_matrix
from ..c2.text_model import make_classifier

TRAITS = psychometric.TRAITS
PKG = Path(__file__).resolve().parents[1]
NORMS_PATH = PKG / "config" / "norms.json"
REPORT_PATH = Path(__file__).with_name("report.md")
QUANTILES = 101                                   # text reference stored as 0th..100th percentile points
IPIP_COLUMN_PREFIX = {"E": "EXT", "N": "EST", "A": "AGR", "C": "CSN", "O": "OPN"}   # our item id -> dataset column
ESSAYS_LABEL = {"OPN": "cOPN", "CON": "cCON", "EXT": "cEXT", "AGR": "cAGR", "NEU": "cNEU"}
SEED = 42


# ------------------------------------------------------------------------------------------ questionnaire
def questionnaire_norms(path: Path) -> dict:
    instrument = psychometric.load_instrument()
    lo, hi = instrument["scale"]["min"], instrument["scale"]["max"]
    column = {i["id"]: IPIP_COLUMN_PREFIX[i["id"][0]] + i["id"][1:] for i in instrument["items"]}
    df = pd.read_csv(path, sep="\t", usecols=[*column.values(), "IPC"], na_values=["NULL"], low_memory=False)
    total = len(df)
    # The dataset's own advice: keep IPC == 1 (only one submission from that IP address), and drop
    # rows with a missing answer (coded 0 or empty).
    df = df[df["IPC"] == 1]
    items = df[list(column.values())]
    df = df[items.notna().all(axis=1) & items.isin(range(lo, hi + 1)).all(axis=1)]

    tables, n_items = {}, {}
    # Average KEYED answer per statement: the baseline for explaining each answer (explain.py).
    item_means = {i["id"]: round(float((df[column[i["id"]]] if i["key"] == 1 else lo + hi - df[column[i["id"]]]).mean()), 4)
                  for i in instrument["items"]}
    for t in TRAITS:
        trait_items = [i for i in instrument["items"] if i["trait"] == t]
        keyed = sum(df[column[i["id"]]] if i["key"] == 1 else lo + hi - df[column[i["id"]]] for i in trait_items)
        n = len(trait_items)
        counts = keyed.astype(int).value_counts()
        below, table = 0, []
        for s in range(lo * n, hi * n + 1):                # mid-rank percentile of every possible keyed sum
            c = int(counts.get(s, 0))
            table.append(round((below + c / 2) / len(df), 4))
            below += c
        tables[t], n_items[t] = table, n
    return {
        "source": "Open-Source Psychometrics Project, IPIP-FFM data (8 Nov 2018), openpsychometrics.org",
        "rows_in_file": total, "n": len(df), "filter": "IPC == 1 and all 50 items answered 1-5",
        "items_per_trait": n_items, "min_keyed_sum": {t: lo * n_items[t] for t in TRAITS},
        "percentile_by_keyed_sum": tables, "item_means": item_means,
    }


# ------------------------------------------------------------------------------------------ text model
def read_essays(path: Path) -> pd.DataFrame:
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return pd.read_csv(path, encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Cannot decode {path}")


def text_norms(path: Path, cache: Path) -> tuple[dict, dict]:
    from .. import text_trait

    model = text_trait.get_predictor().model
    df = read_essays(path)
    texts = df["TEXT"].astype(str).tolist()
    y = {t: (df[ESSAYS_LABEL[t]].astype(str).str.lower() == "y").astype(int).to_numpy() for t in TRAITS}
    C = {t: model.classifiers[t].C for t in TRAITS}

    oof = {t: np.zeros(len(texts)) for t in TRAITS}
    folds = KFold(n_splits=5, shuffle=True, random_state=SEED)
    for k, (tr, va) in enumerate(folds.split(texts), 1):
        features = clone(model.features).set_params(sbert__cache_dir=str(cache))
        train_texts, val_texts = [texts[i] for i in tr], [texts[i] for i in va]
        features.fit(train_texts)
        X_tr, X_va = to_matrix(features.transform(train_texts)), to_matrix(features.transform(val_texts))
        for t in TRAITS:
            clf = make_classifier(C[t], SEED).fit(X_tr, y[t][tr])
            oof[t][va] = clf.predict_proba(X_va)[:, 1]
        print(f"fold {k}/5 done", flush=True)

    points = np.linspace(0, 1, QUANTILES)
    norms = {
        "source": "Essays dataset (Pennebaker & King, 1999), binary Big Five labels",
        "n": len(texts),
        "method": "5-fold out-of-fold P(high) from the deployed feature set and per-trait C "
                  f"({model.metadata.get('candidate', 'text model')})",
        "quantiles": {t: [round(float(q), 5) for q in np.quantile(oof[t], points)] for t in TRAITS},
    }
    metrics = {t: {"accuracy": accuracy_score(y[t], oof[t] >= 0.5),
                   "macro_f1": f1_score(y[t], oof[t] >= 0.5, average="macro"),
                   "share_high": float(y[t].mean()), "C": C[t],
                   "p_high_spread": [float(np.quantile(oof[t], q)) for q in (0.05, 0.5, 0.95)]} for t in TRAITS}
    return norms, metrics


def write_report(metrics: dict, n: int) -> None:
    rows = "\n".join(
        f"| {t} | {m['accuracy']:.3f} | {m['macro_f1']:.3f} | {m['share_high']:.2f} | {m['C']} | "
        f"{m['p_high_spread'][0]:.2f} / {m['p_high_spread'][1]:.2f} / {m['p_high_spread'][2]:.2f} |"
        for t, m in metrics.items())
    mean_f1 = np.mean([m["macro_f1"] for m in metrics.values()])
    REPORT_PATH.write_text(f"""# Text model: out-of-fold check on Essays ({date.today().isoformat()})

Built by `build_norms.py`. 5-fold cross-validation over all {n} essays, using the deployed model's feature
blocks, block weights and per-trait C. Each essay is scored by a model that did not see it.

| Trait | Accuracy | Macro F1 | Share labelled high | C | P(high) 5th / 50th / 95th percentile |
|---|---|---|---|---|---|
{rows}

Mean macro F1: **{mean_f1:.3f}** (proposal target for the text estimators: 0.65).

Caveats: C was chosen during training on (part of) the same essays, so these figures can be slightly
optimistic; a final benchmark should use a held-out split that was never used for tuning.

The narrow P(high) spread is why the raw probability cannot be compared with a questionnaire level:
the out-of-fold distribution above is stored in `config/norms.json` and used to turn P(high) into a
percentile.
""", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ipip", type=Path, required=True, help="IPIP-FFM data-final.csv (tab separated)")
    ap.add_argument("--essays", type=Path, help="essays.csv (omit to rebuild only the questionnaire part)")
    ap.add_argument("--cache", type=Path, help="folder for the Sentence-BERT embedding cache")
    args = ap.parse_args()
    warnings.filterwarnings("ignore", category=UserWarning)

    q = questionnaire_norms(args.ipip)
    print(f"questionnaire norms from {q['n']} respondents", flush=True)
    if args.essays:
        text, metrics = text_norms(args.essays, args.cache)
        write_report(metrics, text["n"])
    else:                                        # keep the existing (slow to build) text reference
        text = json.loads(NORMS_PATH.read_text(encoding="utf-8"))["text"]
    NORMS_PATH.write_text(json.dumps({
        "version": "1.0", "built": date.today().isoformat(),
        "note": "Reference distributions that put questionnaire and text scores on one percentile scale. "
                "Rebuild with calibration/build_norms.py if the instrument or the text model changes.",
        "questionnaire": q, "text": text,
    }, indent=1), encoding="utf-8")
    print(f"wrote {NORMS_PATH}")


if __name__ == "__main__":
    main()
