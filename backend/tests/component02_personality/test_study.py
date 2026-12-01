"""Research participation: informed consent, anonymous storage, withdrawal and export (study_store.py)."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from fastapi.testclient import TestClient

from app.component02_personality import study_store
from app.component02_personality.calibration import export_study, reliability
from app.main import app


class StudyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "PERSONALITY_STUDY_DATABASE_PATH": str(Path(self.temp.name) / "study.sqlite3"),
            "PERSONALITY_DATABASE_PATH": str(Path(self.temp.name) / "p.sqlite3"),
            # Never the real Component 1 database: in the Docker image it is read-only for the test user.
            "SKILL_DATABASE_PATH": str(Path(self.temp.name) / "skills.sqlite3"),
            "PERSONALITY_STUDY_OPEN": "1"})
        self.env.start()
        self.client = TestClient(app)
        self.info = self.client.get("/api/personality/study").json()
        items = self.client.get("/api/personality/questionnaire").json()["items"]
        self.questionnaire = {i["id"]: 4 for i in items} | {"AC1": 4, "AC2": 1}
        self.sjt = {s["id"]: "A" for s in self.client.get("/api/personality/sjt").json()["scenarios"]}

    def tearDown(self):
        self.env.stop()
        self.temp.cleanup()

    def study(self, **overrides):
        context = {q["id"]: q["options"][0] for q in self.info["context_questions"]}
        return {"consent": True, "consent_version": self.info["version"], "context": context, **overrides}

    def assess(self, study, **extra):
        res = self.client.post("/api/personality/assess",
                               json={"questionnaire": self.questionnaire, "sjt": self.sjt, "study": study}, **extra)
        self.assertEqual(res.status_code, 200, res.text)
        return res.json()

    def test_information_lists_consent_points_and_background_questions(self):
        self.assertTrue(self.info["open"])
        self.assertTrue(self.info["points"])
        self.assertEqual({q["id"] for q in self.info["context_questions"]},
                         {"year_of_study", "degree_programme", "work_experience"})

    def test_nothing_is_collected_before_ethics_approval(self):
        self.assertFalse(study_store.load_config()["open"])       # config/study.json ships closed
        with patch.dict(os.environ, {"PERSONALITY_STUDY_OPEN": "0"}):
            self.assertFalse(self.client.get("/api/personality/study").json()["open"])
            data = self.assess(self.study())
        self.assertEqual(data["study_status"], "not_collecting")
        self.assertIsNone(data["study_id"])
        self.assertEqual(study_store.all_records(), [])

    def test_without_consent_nothing_is_saved(self):
        data = self.assess(None)
        self.assertIsNone(data["study_status"])
        self.assertEqual(study_store.all_records(), [])

    def test_consent_saves_answers_under_a_random_id_without_identity(self):
        with patch("app.component01_skill.repository.candidate_for_token", lambda token: "cand-secret"), \
                patch("app.component01_skill.repository.latest_assessment", lambda cid: {"assessment_id": "cv-1"}):
            data = self.assess(self.study(), headers={"Authorization": "Bearer good"})
        self.assertEqual(data["study_status"], "saved")
        self.assertRegex(data["study_id"], r"^S-[0-9A-F]{12}$")
        [record] = study_store.all_records()
        self.assertEqual(record["questionnaire"], self.questionnaire)
        self.assertEqual(record["sjt"], self.sjt)
        self.assertIn("consistency", record["result"])
        stored = json.dumps(record)
        self.assertNotIn("cand-secret", stored)                    # no account / candidate ID
        self.assertNotIn("Bearer", stored)

    def test_retake_with_the_same_id_replaces_the_record(self):
        first = self.assess(self.study())["study_id"]
        self.questionnaire["E1"] = 1
        again = self.assess(self.study(study_id=first))["study_id"]
        self.assertEqual(again, first)
        [record] = study_store.all_records()
        self.assertEqual(record["questionnaire"]["E1"], 1)

    def test_consent_to_an_older_information_text_is_not_enough(self):
        data = self.assess(self.study(consent_version="0.0-old"))
        self.assertEqual(data["study_status"], "consent_outdated")
        self.assertEqual(study_store.all_records(), [])

    def test_background_answers_must_be_listed_options(self):
        res = self.client.post("/api/personality/assess", json={
            "questionnaire": self.questionnaire, "study": self.study(context={"year_of_study": "My name is Nethmi"})})
        self.assertEqual(res.status_code, 422)

    def test_withdrawal_deletes_the_record(self):
        study_id = self.assess(self.study())["study_id"]
        self.assertEqual(self.client.delete(f"/api/personality/study/{study_id}").status_code, 200)
        self.assertEqual(study_store.all_records(), [])
        self.assertEqual(self.client.delete(f"/api/personality/study/{study_id}").status_code, 404)

    def test_export_has_item_columns_for_the_reliability_report(self):
        self.assess(self.study())
        self.questionnaire["E1"] = 2
        self.assess(self.study())                                  # a second participant (new random ID)
        df = pd.DataFrame([export_study.flatten(r) for r in study_store.all_records()])
        self.assertEqual(len(df), 2)
        for column in ("E1", "O10", "S1", "year_of_study", "OPN_fused", "consistency_score"):
            self.assertIn(column, df.columns)
        self.assertEqual(list(reliability.keyed_items(df, "EXT").columns)[0], "E1")


if __name__ == "__main__":
    unittest.main()
