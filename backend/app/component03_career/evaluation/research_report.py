"""Report on the user feedback and user study (only participants whose consent is ON right now).

    cd backend && python -m app.component03_career.evaluation.research_report --out evaluation_run/user_study

Feedback ("fits me" / "doesn't fit me" on recommended careers):
  - agreement rate: share of answers that say "fits", overall and by rank (1-5)
  - precision@1: share of participants whose #1 recommendation was marked "fits"
  - Spearman between rank and agreement (negative = higher-ranked careers are agreed with more)
User study (1-5 Likert): mean, SD and 95% CI of clarity, trust and usefulness per section.
Comments are exported to a separate file for qualitative analysis.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from ...auth import profile, repository
from .. import research
from ..explanation_quality import spearman


def consented_participants(db):
    profile.ensure_schema(db)
    rows = db.execute("SELECT account FROM auth_profiles WHERE research_consent = 1").fetchall()
    return {research.participant({"key": row["account"]}) for row in rows}


def _stats(values):
    a = np.asarray(values, dtype=float)
    if not len(a):
        return None
    half = 1.96 * a.std(ddof=1) / np.sqrt(len(a)) if len(a) > 1 else 0.0
    return {"n": int(len(a)), "mean": round(float(a.mean()), 3), "sd": round(float(a.std(ddof=1)), 3) if len(a) > 1 else 0.0,
            "ci95": [round(float(a.mean() - half), 3), round(float(a.mean() + half), 3)]}


def build(db):
    research.ensure_schema(db)
    allowed = consented_participants(db)
    feedback = [dict(r) for r in db.execute("SELECT * FROM c3_feedback").fetchall() if r["participant"] in allowed]
    study = [dict(r) for r in db.execute("SELECT * FROM c3_study").fetchall() if r["participant"] in allowed]

    by_rank = defaultdict(list)
    for row in feedback:
        by_rank[row["ranking"]].append(1 if row["verdict"] > 0 else 0)
    first = defaultdict(list)
    for row in feedback:
        if row["ranking"] == 1:
            first[row["participant"]].append(1 if row["verdict"] > 0 else 0)
    ranks = [row["ranking"] for row in feedback]
    agrees = [1 if row["verdict"] > 0 else 0 for row in feedback]
    report = {
        "participants": len({r["participant"] for r in feedback} | {r["participant"] for r in study}),
        "feedback": {
            "answers": len(feedback),
            "agreement_rate": _stats(agrees),
            "by_rank": {str(rank): _stats(values) for rank, values in sorted(by_rank.items())},
            "precision_at_1": round(float(np.mean([max(v) for v in first.values()])), 3) if first else None,
            "rank_agreement_spearman": round(spearman(ranks, agrees), 3) if len(set(ranks)) > 1 else None,
        },
        "study": {section: {measure: _stats([r[measure] for r in study if r["section"] == section])
                            for measure in ("clarity", "trust", "usefulness")}
                  for section in research.SECTIONS if any(r["section"] == section for r in study)},
        "note": "Only participants whose research consent is currently on are included. Small samples: read CIs.",
    }
    comments = [{"section": r["section"], "comment": r["comment"]} for r in study if r["comment"]]
    return report, comments


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default="evaluation_run/user_study")
    args = parser.parse_args()
    with repository.connection() as db:
        report, comments = build(db)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (out / "comments.json").write_text(json.dumps(comments, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
