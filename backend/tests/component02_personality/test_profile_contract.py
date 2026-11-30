"""The saved profile Component 03 reads includes the Personality Consistency Score (INTEGRATION.md)."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

AUTH = {"Authorization": "Bearer good"}


class ProfileContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.patches = [
            patch.dict(os.environ, {"PERSONALITY_DATABASE_PATH": str(Path(self.temp.name) / "p.sqlite3")}),
            patch("app.component01_skill.repository.candidate_for_token", lambda token: "cand-c" if token == "good" else None),
            patch("app.component01_skill.repository.latest_assessment", lambda cid: {"assessment_id": "cv-1"}),
        ]
        for p in self.patches:
            p.start()
        self.client = TestClient(app)
        items = self.client.get("/api/personality/questionnaire").json()["items"]
        self.questionnaire = {i["id"]: 5 for i in items} | {"AC1": 4, "AC2": 1}
        self.sjt = {s["id"]: "C" for s in self.client.get("/api/personality/sjt").json()["scenarios"]}

    def tearDown(self):
        for p in reversed(self.patches):
            p.stop()
        self.temp.cleanup()

    def saved_profile(self, body):
        res = self.client.post("/api/personality/assess", json=body, headers=AUTH)
        self.assertEqual(res.status_code, 200, res.text)
        profile = self.client.get("/api/personality/profile/cand-c", headers=AUTH)
        self.assertEqual(profile.status_code, 200, profile.text)
        return res.json(), profile.json()

    def test_profile_carries_consistency_score_and_flags(self):
        assessed, profile = self.saved_profile({"questionnaire": self.questionnaire, "sjt": self.sjt})
        c = profile["consistency"]
        self.assertEqual(profile["schema_version"], "1.0")            # Component 03 only accepts 1.0
        self.assertEqual(c["score"], assessed["consistency"]["score"])
        self.assertEqual(c["band"], assessed["consistency"]["band"]["label"])
        self.assertEqual(c["flagged_traits"], assessed["consistency"]["flagged_traits"])
        self.assertEqual(set(c["per_trait"]), {"OPN", "CON", "EXT", "AGR", "NEU"})
        self.assertEqual(set(c["per_trait"]["CON"]),
                         {"questionnaire", "behavioural", "divergence", "flagged", "direction"})
        self.assertEqual(profile["fusion_version"], assessed["fusion_version"])
        self.assertEqual(len(profile["soft_skills"]), 18)               # existing fields unchanged
        self.assertEqual(profile["evidence"]["CON"], assessed["explanations"]["CON"]["top_evidence"])

    def test_questionnaire_only_profile_has_no_consistency(self):
        _, profile = self.saved_profile({"questionnaire": self.questionnaire})
        self.assertIsNone(profile["consistency"])

    def test_profile_saved_before_this_change_still_loads(self):
        from app.component02_personality import profile_store, soft_skill_mapping
        traits = {t: 0.5 for t in ("OPN", "CON", "EXT", "AGR", "NEU")}
        profile_store.save("cand-c", {"assessment_id": "cv-1", "traits": traits, "confidence": {},
                                      "sources": ["questionnaire"], "generated_at": "2026-10-01T00:00:00+00:00",
                                      "soft_skills": soft_skill_mapping.soft_skills(traits),
                                      "mapping_version": soft_skill_mapping.MAPPING_VERSION})
        profile = self.client.get("/api/personality/profile/cand-c", headers=AUTH)
        self.assertEqual(profile.status_code, 200, profile.text)
        self.assertIsNone(profile.json()["consistency"])


if __name__ == "__main__":
    unittest.main()
