"""Export the study responses (study_store) to one CSV row per participant, for analysis.

Researcher-only: reads the local database directly; the website has no download. The CSV has the
item columns E1..O10 that reliability.py --responses expects, so the questionnaire reliability on
the study sample (proposal Objective 2) is:

    venv/Scripts/python.exe -m app.component02_personality.calibration.export_study --out study.csv
    venv/Scripts/python.exe -m app.component02_personality.calibration.reliability --responses study.csv

Keep the CSV private: it holds the students' written answers.
"""
import argparse
from pathlib import Path

import pandas as pd

from .. import study_store

TRAITS = ["OPN", "CON", "EXT", "AGR", "NEU"]


def flatten(record: dict) -> dict:
    result, sources = record["result"], record["result"]["sources"]
    row = {k: record[k] for k in ("study_id", "created_at", "updated_at", "consent_version")}
    row.update(record.get("context", {}))
    row.update({f"version_{k}": v for k, v in record.get("versions", {}).items()})
    row.update(record.get("questionnaire") or {})                                   # E1..O10, AC1, AC2
    row.update(record.get("sjt") or {})                                             # S1..S10
    for k, text in enumerate(record.get("answers") or [], 1):
        row[f"answer_{k}"], row[f"answer_{k}_words"] = text, len(text.split())
    q, s, x = sources.get("questionnaire"), sources.get("situational_judgement"), sources.get("text")
    consistency = result.get("consistency") or {}
    if q:
        row["attention_passed"], row["questionnaire_valid"] = q["attention_passed"], q["valid"]
    for t in TRAITS:
        per = (consistency.get("per_trait") or {}).get(t, {})
        row.update({
            f"{t}_questionnaire_level": q["traits"][t] if q else None,
            f"{t}_questionnaire_percentile": q["percentiles"][t] if q else None,
            f"{t}_scenarios": s["traits"][t] if s else None,
            f"{t}_text_p_high": x["traits"][t] if x else None,
            f"{t}_text_percentile": x["percentiles"][t] if x else None,
            f"{t}_behavioural": result["behavioural"].get(t),
            f"{t}_fused": result["traits"][t],
            f"{t}_divergence": per.get("divergence"),
            f"{t}_flagged": per.get("flagged"),
        })
    row["consistency_score"] = consistency.get("score")
    row["consistency_band"] = (consistency.get("band") or {}).get("label")
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True, help="CSV file to write")
    args = ap.parse_args()
    rows = [flatten(r) for r in study_store.all_records()]
    pd.DataFrame(rows).to_csv(args.out, index=False, encoding="utf-8")
    print(f"wrote {len(rows)} participant(s) to {args.out} (from {study_store.database_path()})")


if __name__ == "__main__":
    main()
