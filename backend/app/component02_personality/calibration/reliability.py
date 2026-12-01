"""Scale reliability of the Big Five questionnaire (proposal Objective 2: Cronbach's alpha >= 0.70 per trait).

For each trait's 10 keyed statements it reports
    alpha                  - how consistently the statements measure one trait (0-1)
    item-total correlation - how well one statement agrees with the other statements of its trait
    alpha if deleted       - alpha without that statement (higher than alpha = the statement weakens the scale)

Run on the public IPIP-FFM data now; run on the study's own responses once they are collected
(a CSV with one column per item id, E1..O10, answers 1-5).

    venv/Scripts/python.exe -m app.component02_personality.calibration.reliability \
        --ipip "C:/Users/<you>/Downloads/archive/IPIP-FFM-data-8Nov2018/data-final.csv"
    venv/Scripts/python.exe -m app.component02_personality.calibration.reliability --responses study.csv
"""
import argparse
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from .. import psychometric
from .build_norms import IPIP_COLUMN_PREFIX

TRAITS = psychometric.TRAITS
TRAIT_NAMES = {"OPN": "Openness", "CON": "Conscientiousness", "EXT": "Extraversion",
               "AGR": "Agreeableness", "NEU": "Neuroticism"}
TARGET = 0.70


def read_ipip(path: Path) -> tuple[pd.DataFrame, str]:
    """IPIP-FFM data as item-id columns (E1..O10), filtered as for the norms (IPC == 1, all answered)."""
    instrument = psychometric.load_instrument()
    lo, hi = instrument["scale"]["min"], instrument["scale"]["max"]
    column = {IPIP_COLUMN_PREFIX[i["id"][0]] + i["id"][1:]: i["id"] for i in instrument["items"]}
    df = pd.read_csv(path, sep="\t", usecols=[*column, "IPC"], na_values=["NULL"], low_memory=False)
    df = df[df["IPC"] == 1].drop(columns="IPC").rename(columns=column)
    df = df[df.notna().all(axis=1) & df.isin(range(lo, hi + 1)).all(axis=1)].astype(int)
    return df, "Open-Source Psychometrics Project IPIP-FFM data (IPC == 1, all 50 items answered)"


def keyed_items(df: pd.DataFrame, trait: str) -> pd.DataFrame:
    instrument = psychometric.load_instrument()
    lo, hi = instrument["scale"]["min"], instrument["scale"]["max"]
    items = [i for i in instrument["items"] if i["trait"] == trait]
    return pd.DataFrame({i["id"]: df[i["id"]] if i["key"] == 1 else lo + hi - df[i["id"]] for i in items})


def item_analysis(X: pd.DataFrame) -> dict:
    """Alpha for one scale, and per item: corrected item-total correlation and alpha if deleted."""
    values = X.to_numpy(dtype=float)
    total = values.sum(axis=1)
    items = []
    for k, item in enumerate(X.columns):
        rest = total - values[:, k]
        items.append({"id": item,
                      "item_total_r": float(np.corrcoef(values[:, k], rest)[0, 1]),
                      "alpha_if_deleted": psychometric.cronbach_alpha(np.delete(values, k, axis=1))})
    return {"alpha": psychometric.cronbach_alpha(values), "n": len(X), "items": items}


def report(df: pd.DataFrame, source: str) -> str:
    texts = {i["id"]: i["text"] for i in psychometric.load_instrument()["items"]}
    results = {t: item_analysis(keyed_items(df, t)) for t in TRAITS}
    rows = "\n".join(f"| {TRAIT_NAMES[t]} | {r['alpha']:.3f} | {'yes' if r['alpha'] >= TARGET else '**no**'} |"
                     for t, r in results.items())
    detail = []
    for t, r in results.items():
        detail.append(f"\n### {TRAIT_NAMES[t]} (alpha {r['alpha']:.3f})\n\n"
                      "| Item | Statement | Item-total r | Alpha if deleted |\n|---|---|---|---|")
        for i in sorted(r["items"], key=lambda i: i["item_total_r"]):
            flag = " ⚠" if i["alpha_if_deleted"] > r["alpha"] else ""
            detail.append(f"| {i['id']} | {texts[i['id']]} | {i['item_total_r']:.3f} | {i['alpha_if_deleted']:.3f}{flag} |")
    return f"""# Questionnaire reliability: Cronbach's alpha ({date.today().isoformat()})

Source: {source}. Respondents: {len(df):,}.
Target (proposal Objective 2): alpha >= {TARGET:.2f} for every trait.

| Trait | Cronbach's alpha | Meets target |
|---|---|---|
{rows}

Item-total r is the corrected correlation (the statement against the sum of the trait's OTHER statements).
⚠ marks a statement whose removal would raise alpha. Statements are listed weakest first.
{chr(10).join(detail)}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--ipip", type=Path, help="IPIP-FFM data-final.csv (public reference sample)")
    src.add_argument("--responses", type=Path, help="study responses CSV: one column per item id (E1..O10)")
    ap.add_argument("--out", type=Path, help="report file (default: calibration/reliability_<source>.md)")
    args = ap.parse_args()
    if args.ipip:
        df, source = read_ipip(args.ipip)
        out = args.out or Path(__file__).with_name("reliability_public.md")
    else:
        df, source = pd.read_csv(args.responses), f"study responses ({args.responses.name})"
        out = args.out or Path(__file__).with_name("reliability_study.md")
    out.write_text(report(df, source), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
