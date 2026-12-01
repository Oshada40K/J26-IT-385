"""Expert check sheet for the "Why this score?" explanations (calibration/explanation_check.py)."""
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from app.component02_personality import explain, fusion, psychometric, sjt
from app.component02_personality.calibration import explanation_check as ec

INSTRUMENT, KEY = psychometric.load_instrument(), sjt.load_key()


def record(study_id="S-TEST", seed=0):
    """A study record as router._save_study stores it (questionnaire and scenarios; no text model needed)."""
    answers = {i["id"]: 1 + (k * 7 + seed) % 5 for k, i in enumerate(INSTRUMENT["items"])}
    answers.update({c["id"]: c["expected"] for c in INSTRUMENT["attention_checks"]})
    choices = {s["id"]: s["options"][(k + seed) % len(s["options"])]["id"] for k, s in enumerate(KEY["scenarios"])}
    q, s = psychometric.score_responses(answers, INSTRUMENT), sjt.score_responses(choices, KEY)
    fused = fusion.combine(q, s, None)
    evidence = {t: e["top_evidence"] for t, e in explain.build(fused, answers, choices, None).items()}
    return {"study_id": study_id, "questionnaire": answers, "sjt": choices, "answers": None,
            "result": {"traits": fused["traits"], "consistency": fused["consistency"], "evidence": evidence}}


class EvidenceTextTests(unittest.TestCase):
    def test_wording_for_every_kind(self):
        self.assertEqual(ec.evidence_text({"kind": "statement", "answer": "Agree", "text": "I am the life of the party."}),
                         'Answered "Agree" to "I am the life of the party."')
        self.assertEqual(ec.evidence_text({"kind": "scenario", "topic": "Deadline", "choice_text": "Plan it"}),
                         'Deadline: chose "Plan it"')
        self.assertEqual(ec.evidence_text({"kind": "answer", "answer_index": 1, "words": ["we", "team"]}),
                         'Written answer 2 (teamwork) (words such as "we", "team")')
        self.assertEqual(ec.evidence_text({"kind": "style", "label": "Sentence length"}), "Writing style: sentence length")
        self.assertEqual(ec.evidence_text({"kind": "meaning", "label": "The overall meaning of your writing"}),
                         "The overall meaning of your writing")

    def test_levels(self):
        self.assertEqual(ec.level(0.8), "high")
        self.assertEqual(ec.level(0.5), "around average")
        self.assertEqual(ec.level(0.2), "low")


class MakeTests(unittest.TestCase):
    def test_sample_skips_records_without_evidence_and_is_reproducible(self):
        records = [record(f"S-{k}", k) for k in range(6)] + [{"study_id": "S-old", "result": {}}]
        picked = ec.sample(records, 4, seed=1)
        self.assertEqual(len(picked), 4)
        self.assertNotIn("S-old", [r["study_id"] for r in picked])
        self.assertEqual(picked, ec.sample(records, 4, seed=1))
        self.assertEqual(len(ec.sample(records, 50, seed=1)), 6)

    def test_writes_cases_sheet_and_instructions_without_study_ids(self):
        records = [record("S-SECRET1", 0), record("S-SECRET2", 1)]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            self.assertEqual(ec.make(records, out, demo=False), 2)
            cases = (out / "cases.md").read_text(encoding="utf-8")
            sheet = pd.read_csv(out / "sheet.csv", encoding="utf-8-sig", dtype=str, keep_default_na=False)
            self.assertTrue((out / "instructions.md").exists())
        self.assertNotIn("S-SECRET", cases)                      # experts see case numbers only
        self.assertIn("## C01", cases)
        self.assertEqual(set(sheet.case), {"C01", "C02"})
        n_evidence = sum(len(r["result"]["evidence"][t]) for r in records for t in ec.TRAITS)
        self.assertEqual((sheet.row == "evidence").sum(), n_evidence)
        self.assertEqual((sheet.row == "overall").sum(), 2 * 5)
        self.assertTrue((sheet.sensible == "").all())


class ScoreTests(unittest.TestCase):
    def sheet(self, answers):
        rows = [{"case": "C01", "trait": "Openness", "score": "60", "row": "evidence", "rank": str(k % 5 + 1),
                 "source": ["Questionnaire", "Scenario", "Writing"][k % 3], "direction": "raises",
                 "evidence": f"e{k}", "sensible": a, "comment": ""} for k, a in enumerate(answers)]
        rows.append({"case": "C01", "trait": "Openness", "score": "60", "row": "overall", "rank": "", "source": "",
                     "direction": "", "evidence": "Overall", "sensible": "yes", "comment": ""})
        return pd.DataFrame(rows)

    def test_agreement_ignores_unsure_and_blank(self):
        df = self.sheet(["yes", "yes", "yes", "no", "unsure", ""])
        a = ec.agreement(df[df.row == "evidence"])
        self.assertAlmostEqual(a["rate"], 0.75)
        self.assertEqual((a["n"], a["unsure"], a["blank"]), (4, 1, 1))

    def test_report_with_two_experts(self):
        one = self.sheet(["yes", "yes", "no", "yes"] * 5)
        two = self.sheet(["yes", "no", "no", "yes"] * 5)
        text = ec.score({"expert1": one, "expert2": two})
        self.assertIn("**Pooled agreement:", text)
        self.assertIn("| expert1 | 75% | 20 |", text)
        self.assertIn("| expert2 | 50% | 20 |", text)
        self.assertIn("Cohen's kappa", text)
        self.assertIn("| expert1 / expert2 | 75% |", text)

    def test_rejects_unknown_answers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sheet.csv"
            self.sheet(["yes", "maybe"]).to_csv(path, index=False, encoding="utf-8-sig")
            with self.assertRaises(ValueError):
                ec.read_sheet(path)
            self.sheet([" Yes ", "NO"]).to_csv(path, index=False, encoding="utf-8-sig")
            self.assertEqual(list(ec.read_sheet(path).sensible), ["yes", "no", "yes"])


if __name__ == "__main__":
    unittest.main()
