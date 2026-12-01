"""Expert check of the "Why this score?" explanations (proposal Objective 5 and Table 5: at least 75% agreement
between the SHAP evidence and expert judgement on a sampled subset).

Step 1, make the material for the experts from a random sample of study participants (study_store):

    venv/Scripts/python.exe -m app.component02_personality.calibration.explanation_check make --n 20

  Writes, in --out (default backend/.data/explanation_check, git-ignored: it holds the students' writing):
    cases.md          each sampled student's answers, scenario choices and writing, then per trait the score and
                      the evidence the website showed them ("Why this score?"), numbered
    sheet.csv         one row per piece of evidence: the expert fills "sensible" (yes / no / unsure) and may add
                      a comment; one "overall" row per trait asks whether the list as a whole explains the score
    instructions.md   what the expert is asked to do
  Give every expert their own copy of sheet.csv (e.g. sheet_expert1.csv). Before data collection, ``--demo``
  builds practice cases instead (real IPIP-FFM answers, simulated scenario choices, Essays writing), to pilot the
  sheet with the supervisor:

    ... explanation_check make --demo --ipip <data-final.csv> --essays <essays.csv>

Step 2, score the filled sheets (one per expert):

    venv/Scripts/python.exe -m app.component02_personality.calibration.explanation_check score \
        sheet_expert1.csv sheet_expert2.csv sheet_expert3.csv

  Writes explanation_check_report.md next to the sheets: agreement per expert and pooled (target 75%), by
  source, trait and rank, and with two or more experts their agreement with each other (Cohen's kappa).
"""
import argparse
import random
from datetime import date
from itertools import combinations
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score

from .. import psychometric, sjt, study_store

TRAITS = psychometric.TRAITS
NAMES = {"OPN": "Openness", "CON": "Conscientiousness", "EXT": "Extraversion", "AGR": "Agreeableness",
         "NEU": "Neuroticism"}
# The four writing prompts, in the order the website sends the answers (PersonalityProfile.jsx QUESTIONS).
PROMPTS = [("Problem solving", "Describe how you usually approach a difficult problem in your studies or a project."),
           ("Teamwork", "How do you work with others in a team? What role do you usually take?"),
           ("Handling challenges", "Tell us about a time something went wrong or you faced a setback. How did you react?"),
           ("Learning style", "How do you prefer to learn something completely new to you?")]
SOURCE = {"questionnaire": "Questionnaire", "situational_judgement": "Scenario", "text": "Writing"}
ANSWERS = {"yes", "no", "unsure"}
TARGET = 0.75
DEFAULT_OUT = Path(__file__).resolve().parents[3] / ".data" / "explanation_check"


# ---------------------------------------------------------------- step 1: material for the experts
def evidence_text(e: dict) -> str:
    """The same wording as the website's "Why this score?" (PersonalityProfile.jsx evidenceText)."""
    if e["kind"] == "statement":
        return f'Answered "{e["answer"]}" to "{e["text"]}"'
    if e["kind"] == "scenario":
        return f'{e["topic"]}: chose "{e["choice_text"]}"'
    if e["kind"] == "answer":
        label = PROMPTS[e["answer_index"]][0] if e["answer_index"] < len(PROMPTS) else "Writing"
        words = f' (words such as {", ".join(chr(34) + w + chr(34) for w in e["words"])})' if e.get("words") else ""
        return f"Written answer {e['answer_index'] + 1} ({label.lower()}){words}"
    if e["kind"] == "style":
        return f"Writing style: {e['label'][0].lower()}{e['label'][1:]}"
    return e["label"]


def level(score: float) -> str:
    return "high" if score >= 0.65 else "low" if score < 0.35 else "around average"


def sample(records: list[dict], n: int, seed: int) -> list[dict]:
    usable = [r for r in records if r.get("result", {}).get("evidence")]
    return random.Random(seed).sample(usable, min(n, len(usable)))


def case_markdown(case_id: str, record: dict) -> str:
    instrument, key = psychometric.load_instrument(), sjt.load_key()
    labels = instrument["scale"]["labels"]
    lo = instrument["scale"]["min"]
    result = record["result"]
    out = [f"## {case_id}\n"]
    if record.get("questionnaire"):
        out.append("**Questionnaire** (1 = disagree ... 5 = agree)\n\n| Statement | Trait | Answer |\n|---|---|---|")
        out += [f"| {i['text']}{' (reverse scored)' if i['key'] == -1 else ''} | {NAMES[i['trait']]} | "
                f"{labels[record['questionnaire'][i['id']] - lo]} |" for i in instrument["items"]]
        out.append("")
    if record.get("sjt"):
        out.append("**Scenarios**\n")
        for s in key["scenarios"]:
            chosen = next(o for o in s["options"] if o["id"] == record["sjt"][s["id"]])
            out.append(f"* {s['topic']}: {s['text']}  \n  Chose: \"{chosen['text']}\"")
        out.append("")
    if record.get("answers"):
        out.append("**Writing**\n")
        for k, text in enumerate(record["answers"]):
            label, prompt = PROMPTS[k] if k < len(PROMPTS) else ("Writing", "")
            out.append(f"{k + 1}. *{label}: {prompt}*\n\n   > {text}\n")
    out.append("**Scores and the evidence shown to the student** (strongest first; raises / lowers the score)\n")
    for t in TRAITS:
        score = result["traits"][t]
        out.append(f"### {case_id} {NAMES[t]}: {round(100 * score)} out of 100 ({level(score)})\n")
        out += [f"{k}. [{SOURCE[e['source']]}] {e['direction']}: {evidence_text(e)}"
                for k, e in enumerate(result["evidence"][t], 1)]
        out.append("")
    return "\n".join(out)


def sheet_rows(case_id: str, record: dict) -> list[dict]:
    rows = []
    for t in TRAITS:
        score = round(100 * record["result"]["traits"][t])
        base = {"case": case_id, "trait": NAMES[t], "score": score}
        for k, e in enumerate(record["result"]["evidence"][t], 1):
            rows.append({**base, "row": "evidence", "rank": k, "source": SOURCE[e["source"]],
                         "direction": e["direction"], "evidence": evidence_text(e), "sensible": "", "comment": ""})
        rows.append({**base, "row": "overall", "rank": "", "source": "", "direction": "",
                     "evidence": "Overall: do these reasons together explain this score?", "sensible": "", "comment": ""})
    return rows


INSTRUCTIONS = """# Checking the "Why this score?" explanations

Thank you for helping. For each student in `cases.md` you will see their questionnaire answers, scenario choices
and four written answers, then their five personality scores. Each score has a short list of the answers that
moved it most ("raises" or "lowers" the score), exactly as the student saw it.

In `sheet.csv`, for every **evidence** row, fill the `sensible` column:

* **yes**: this is a sensible reason for this score. Given what the student wrote or answered, you would accept
  it as evidence for this trait, in this direction.
* **no**: it is not a sensible reason (wrong trait, wrong direction, or not meaningful).
* **unsure**: you cannot tell.

For every **overall** row: **yes** if the list as a whole explains the score, **no** if something important is
missing or the list is misleading. Use `comment` for anything you want to add (for example, the evidence you would
have cited instead).

Please judge each row on its own and do not discuss the cases with the other reviewers until you have finished.
Scores are percentiles: 50 is average, above 65 high, below 35 low.
"""


def demo_records(n: int, seed: int, ipip: Path, essays: Path) -> list[dict]:
    """Practice cases through the real /assess code: real IPIP-FFM answers, simulated scenario choices
    (validate_consistency.simulate_behaviour), and four ~110-word pieces of an Essays text as the writing."""
    import numpy as np
    from scipy.stats import norm

    from ..router import assess
    from ..schemas import AssessRequest
    from .build_norms import read_essays
    from .reliability import read_ipip
    from .validate_consistency import simulate_behaviour, text_validity

    rng = np.random.default_rng(seed)
    instrument = psychometric.load_instrument()
    checks = {c["id"]: c["expected"] for c in instrument["attention_checks"]}
    people = read_ipip(ipip)[0].sample(n, random_state=seed)
    texts = [t.split() for t in read_essays(essays)["TEXT"].astype(str) if len(t.split()) >= 440]
    rho_text = text_validity()
    records = []
    for k, answers in enumerate(people.to_dict("records")):
        questionnaire = {**{i: int(v) for i, v in answers.items()}, **checks}
        pct = psychometric.score_responses(questionnaire, instrument)["percentiles"]
        z = {t: float(norm.ppf(np.clip(pct[t], 0.001, 0.999))) for t in TRAITS}
        choices, _ = simulate_behaviour(z, rng, 0.35, rho_text, 1.5)
        words = texts[int(rng.integers(len(texts)))]
        writing = [" ".join(words[i * 110:(i + 1) * 110]) for i in range(4)]
        r = assess(AssessRequest(questionnaire=questionnaire, sjt=choices, answers=writing), None)
        records.append({"study_id": f"DEMO-{k + 1:02d}", "questionnaire": questionnaire, "sjt": choices,
                        "answers": writing, "result": {"traits": r.traits, "consistency": r.consistency,
                                                       "evidence": {t: e["top_evidence"] for t, e in r.explanations.items()}}})
        print(f"demo case {k + 1}/{n}", flush=True)
    return records


def make(records: list[dict], out: Path, demo: bool) -> int:
    out.mkdir(parents=True, exist_ok=True)
    cases = [(f"{'DEMO' if demo else 'C'}{k:02d}", r) for k, r in enumerate(records, 1)]
    title = "Practice cases (DEMO: not real students)" if demo else "Cases for the explanation check"
    (out / "cases.md").write_text(f"# {title} ({date.today().isoformat()})\n\n" + "\n\n".join(
        case_markdown(cid, r) for cid, r in cases), encoding="utf-8")
    pd.DataFrame([row for cid, r in cases for row in sheet_rows(cid, r)]).to_csv(
        out / "sheet.csv", index=False, encoding="utf-8-sig")              # BOM so Excel shows quotes and arrows
    (out / "instructions.md").write_text(INSTRUCTIONS, encoding="utf-8")
    return len(cases)


# ---------------------------------------------------------------- step 2: score the experts' sheets
def read_sheet(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    df["sensible"] = df["sensible"].str.strip().str.lower()
    bad = df[(df.sensible != "") & ~df.sensible.isin(ANSWERS)]
    if len(bad):
        raise ValueError(f"{path.name}: 'sensible' must be yes, no or unsure (rows {', '.join(map(str, bad.index[:5] + 2))})")
    return df


def agreement(df: pd.DataFrame) -> dict:
    """Share of 'yes' among the yes/no answers; unsure and blank rows are counted but not in the rate."""
    decided = df[df.sensible.isin({"yes", "no"})]
    return {"rate": (decided.sensible == "yes").mean() if len(decided) else float("nan"), "n": len(decided),
            "unsure": int((df.sensible == "unsure").sum()), "blank": int((df.sensible == "").sum())}


def score(sheets: dict[str, pd.DataFrame]) -> str:
    pct = lambda x: "–" if x != x else f"{100 * x:.0f}%"
    pooled = pd.concat([df.assign(expert=name) for name, df in sheets.items()], ignore_index=True)
    evidence, overall = pooled[pooled.row == "evidence"], pooled[pooled.row == "overall"]
    main = agreement(evidence)
    lines = [f"# Explanation check: agreement with expert judgement ({date.today().isoformat()})\n",
             f"Built by `explanation_check.py score` from {len(sheets)} expert sheet(s). Agreement = share of the "
             f"evidence rated **sensible** among the rows rated yes or no (unsure and blank rows are listed separately). "
             f"Target (proposal Table 5): at least {pct(TARGET)}.\n",
             f"**Pooled agreement: {pct(main['rate'])}** over {main['n']} ratings "
             f"({'target met' if main['rate'] >= TARGET else 'below the target'}); {main['unsure']} unsure, "
             f"{main['blank']} not rated.\n",
             "## Per expert\n", "| Expert | Evidence rated sensible | Ratings | Unsure | Not rated | Overall lists accepted |",
             "|---|---|---|---|---|---|"]
    for name in sheets:
        a, o = agreement(evidence[evidence.expert == name]), agreement(overall[overall.expert == name])
        lines.append(f"| {name} | {pct(a['rate'])} | {a['n']} | {a['unsure']} | {a['blank']} | {pct(o['rate'])} |")
    for column, title in (("source", "By source"), ("trait", "By trait"), ("rank", "By rank (1 = strongest)")):
        lines += [f"\n## {title}\n", f"| {column.capitalize()} | Rated sensible | Ratings |", "|---|---|---|"]
        for value, g in evidence.groupby(column, sort=column != "trait"):
            a = agreement(g)
            lines.append(f"| {value} | {pct(a['rate'])} | {a['n']} |")
    if len(sheets) > 1:
        lines += ["\n## Agreement between experts (evidence rows both rated yes or no)\n",
                  "| Experts | Same answer | Cohen's kappa | Rows |", "|---|---|---|---|"]
        for (a_name, a), (b_name, b) in combinations(sheets.items(), 2):
            both = pd.DataFrame({"a": a.sensible, "b": b.sensible})[(a.row == "evidence").to_numpy()]
            both = both[both.a.isin({"yes", "no"}) & both.b.isin({"yes", "no"})]
            kappa = cohen_kappa_score(both.a, both.b) if both.a.nunique() + both.b.nunique() > 2 else float("nan")
            lines.append(f"| {a_name} / {b_name} | {pct((both.a == both.b).mean()) if len(both) else '–'} | "
                         f"{'–' if kappa != kappa else f'{kappa:.2f}'} | {len(both)} |")
        lines.append("\nKappa corrects the same-answer rate for chance agreement (0.6 or more is usually read as "
                     "substantial); it is undefined when every rating is the same.")
    rejected = evidence[evidence.sensible == "no"]
    if len(rejected):
        lines += ["\n## Evidence rated not sensible\n", "| Expert | Case | Trait | Evidence | Comment |", "|---|---|---|---|---|"]
        lines += [f"| {r.expert} | {r.case} | {r.trait} | {r.direction}: {r.evidence} | {r.comment} |" for r in rejected.itertuples()]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make", help="build cases.md and sheet.csv for the experts")
    m.add_argument("--n", type=int, default=20, help="students to sample")
    m.add_argument("--seed", type=int, default=42)
    m.add_argument("--out", type=Path, default=DEFAULT_OUT)
    m.add_argument("--demo", action="store_true", help="practice cases instead of study participants")
    m.add_argument("--ipip", type=Path, help="IPIP-FFM data-final.csv (--demo)")
    m.add_argument("--essays", type=Path, help="essays.csv (--demo)")
    s = sub.add_parser("score", help="score the filled sheets")
    s.add_argument("sheets", type=Path, nargs="+", help="one filled sheet.csv per expert")
    s.add_argument("--out", type=Path, help="report file (default: next to the first sheet)")
    args = ap.parse_args()

    if args.command == "make":
        if args.demo:
            if not (args.ipip and args.essays):
                ap.error("--demo needs --ipip and --essays")
            records = demo_records(args.n, args.seed, args.ipip, args.essays)
        else:
            records = sample(study_store.all_records(), args.n, args.seed)
            if not records:
                ap.error(f"No study responses with explanations in {study_store.database_path()} (try --demo).")
        count = make(records, args.out, args.demo)
        print(f"wrote {count} case(s) to {args.out}: cases.md, sheet.csv, instructions.md")
    else:
        sheets = {p.stem: read_sheet(p) for p in args.sheets}
        out = args.out or args.sheets[0].parent / "explanation_check_report.md"
        out.write_text(score(sheets), encoding="utf-8")
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
