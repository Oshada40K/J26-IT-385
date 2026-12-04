"""Component 04 tests: CV skills that are not catalogue names (cv_skill_map) and the C4Analyzer rules that use them.

Key principle: a mapping never hides a real skill gap. A full match counts only when the CV has no direct entry for the
catalogue skill (direct evidence wins); a partial (related) match changes no number; unknown skills stay "not covered".
"""
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from app.component04_roadmap import cv_skill_map, service
from app.component04_roadmap.analysis import C4Analyzer
from app.component04_roadmap.c4_engine import ALIASES, C4Engine

ENGINE = C4Analyzer()
needs_models = unittest.skipUnless(ENGINE.models_available(), "trained model files are not present (*.joblib is git-ignored)")
C1_VOCABULARY = Path(__file__).resolve().parents[2] / "app" / "component01_skill" / "data" / "technical_skills.json"

SOFTWARE_DEVELOPERS = "15-1252.00"     # requires REST API Design, HTML and CSS, React, JavaScript
WEB_AND_NODE = "15-1299.07"            # requires Node.js and React
QA_TESTERS = "15-1253.00"              # requires Test Automation and REST API Design

# Every decision in the table: CV skill -> (decision, catalogue skill_id).
EXPECTED = {
    "Express.js": ("full", "SK020"), "REST APIs": ("full", "SK021"), "Responsive design": ("full", "SK017"),
    "Next.js": ("full", "SK018"), "Pytest": ("full", "SK051"), "Jest": ("full", "SK051"), "Cypress": ("full", "SK051"),
    "Playwright": ("full", "SK051"), "Manual testing": ("full", "SK050"), "Regression testing": ("full", "SK050"),
    "Test case design": ("full", "SK050"),
    "Go": ("language", "SK001"), "Ruby": ("language", "SK001"), "Swift": ("language", "SK001"),
    "Rust": ("language", "SK001"), "Dart": ("language", "SK001"),
    "Postman": ("partial", "SK021"), "GraphQL": ("partial", "SK021"), "Vue": ("partial", "SK004"),
    "Flask": ("partial", "SK002"), "FastAPI": ("partial", "SK002"),
    "VS Code": ("none", None), "Redis": ("none", None), "Firebase": ("none", None), "Flutter": ("none", None),
}
METHOD = {"full": "mapped", "language": "language", "partial": "related", "none": "unmapped"}


class Baseline(C4Analyzer):
    """C4 before cv_skill_map: c4_engine's own matching and student_from_json."""
    map_skill = C4Engine.map_skill
    student_from_json = C4Engine.student_from_json


def c1(*skills, confidence="medium"):
    return {"candidate_id": "cand-1", "skills": [{"name": n, "level": lvl, "confidence": confidence} for n, lvl in skills]}


def form(career_id, ratings=None):
    return {"candidate_id": "cand-1", "career_id": career_id,
            "confidence": [{"skill_id": s, "rating": r} for s, r in (ratings or {}).items()],
            "preferences": {"learning_methods": ["video_tutorials"], "weekly_study_hours": 6}, "activity": {}}


def without(out, *keys):
    """The analysis without generated_at and the given per-skill / inputs keys (for whole-output comparisons)."""
    out = json.loads(json.dumps(out))
    out.pop("generated_at")
    for skill in out["skill_gaps"]["skills"]:
        for key in keys:
            skill.pop(key, None)
    for key in keys:
        out["inputs"].pop(key, None)
    return out


class CvSkillTableTests(unittest.TestCase):
    def test_every_decision(self):
        self.assertEqual({d[0] for d in cv_skill_map.CV_SKILL_DECISIONS}, set(EXPECTED))
        for name, (kind, sid) in EXPECTED.items():
            for spelling in next((n,) + s for n, s, *_ in cv_skill_map.CV_SKILL_DECISIONS if n == name):
                with self.subTest(spelling=spelling):
                    got_sid, method = ENGINE.map_skill(spelling)
                    self.assertEqual(method, METHOD[kind])
                    self.assertEqual(got_sid, sid if kind == "full" else None)
                    if kind != "none":
                        self.assertEqual(cv_skill_map.lookup(spelling)["skill_id"], sid)

    def test_table_is_consistent(self):
        spellings = [s for n, sp, *_ in cv_skill_map.CV_SKILL_DECISIONS for s in (n,) + sp]
        self.assertEqual(len({cv_skill_map.compact(s) for s in spellings}), len(spellings), "duplicate spellings")
        for name, _, kind, sid, reason in cv_skill_map.CV_SKILL_DECISIONS:
            self.assertTrue(reason, name)
            self.assertTrue(sid in ENGINE.name if kind != "none" else sid is None, name)

    def test_table_spellings_were_unmatched_before(self):
        """No table entry changes a result C4 already had (exact, alias or fuzzy)."""
        for name, spellings, *_ in cv_skill_map.CV_SKILL_DECISIONS:
            for spelling in (name,) + spellings:
                self.assertEqual(C4Engine.map_skill(ENGINE, spelling), (None, "unmapped"), spelling)

    def test_matching_ignores_case_and_spacing(self):
        for spelling in ("Express.js", "express.js", "EXPRESS JS", "  ExpressJS ", "Express", "express-js", "Express_JS", "ExpressJS"):
            self.assertEqual(ENGINE.map_skill(spelling), ("SK020", "mapped"), spelling)
        self.assertEqual(ENGINE.map_skill("rest   APIs"), ("SK021", "mapped"))

    def test_existing_matches_unchanged(self):
        names = list(ENGINE.name.values()) + list(ALIASES) + ["reactjs", "Javascript", "Pythn", "Unknownium", "GitHub"]
        if C1_VOCABULARY.exists():
            names += list(json.loads(C1_VOCABULARY.read_text(encoding="utf-8")))
        for name in names:
            base = C4Engine.map_skill(ENGINE, name)
            if base[0] is not None:
                self.assertEqual(ENGINE.map_skill(name), base, name)

    def test_c1_vocabulary_has_a_decision(self):
        """Guard (read-only): every Component 01 skill is matched by C4 or has a decision in cv_skill_map. A new C1 skill
        without one SKIPS this test (it never fails), so Component 01's changes never break Component 04's tests."""
        if not C1_VOCABULARY.exists():
            self.skipTest(f"Component 01 vocabulary not found at {C1_VOCABULARY}")
        names = list(json.loads(C1_VOCABULARY.read_text(encoding="utf-8"))) + ["GitHub"]
        missing = [n for n in names if C4Engine.map_skill(ENGINE, n)[0] is None and cv_skill_map.lookup(n) is None]
        if missing:
            self.skipTest(f"New Component 01 skills without a C4 decision (add them to cv_skill_map.py): {missing}")


class CvSkillRuleTests(unittest.TestCase):
    """Rules applied in C4Analyzer.student_from_json (no models needed)."""

    def student(self, *skills, career_id=SOFTWARE_DEVELOPERS):
        return ENGINE.student_from_json(c1(*skills), {}, None, career_id)

    def test_direct_evidence_wins(self):
        self.assertEqual(self.student(("HTML", 2), ("CSS", 2), ("Responsive design", 3))["proficiencies"]["SK017"], 0.4)
        self.assertEqual(self.student(("Responsive design", 3))["proficiencies"]["SK017"], 0.6)
        self.assertEqual(self.student(("React", 2), ("Next.js", 4))["proficiencies"]["SK018"], 0.4)
        self.assertEqual(self.student(("Next.js", 4), ("React", 2))["proficiencies"]["SK018"], 0.4)   # order does not matter
        self.assertEqual(self.student(("Next.js", 3))["proficiencies"]["SK018"], 0.6)
        self.assertEqual(self.student(("Manual testing", 2), ("Regression testing", 3))["proficiencies"]["SK050"], 0.6)

    def test_direct_evidence_keeps_its_strength(self):
        st = ENGINE.student_from_json({"candidate_id": "c", "skills": [
            {"name": "HTML", "level": 2, "confidence": "low"},
            {"name": "Responsive design", "level": 4, "confidence": "high"}]}, {}, None, SOFTWARE_DEVELOPERS)
        self.assertEqual((st["proficiencies"]["SK017"], st["evidence"]["SK017"]), (0.4, 1))
        self.assertEqual([m["counted"] for m in st["skill_mapping"] if m["method"] == "mapped"], [False])

    def test_language_rule(self):
        self.assertEqual(self.student(("Python", 4), ("Go", 2))["proficiencies"]["SK001"], 0.8)
        self.assertEqual(self.student(("Go", 4), ("Python", 2))["proficiencies"]["SK001"], 0.8)
        self.assertEqual(self.student(("Programming Fundamentals", 1), ("Go", 4))["proficiencies"]["SK001"], 0.2)
        st = self.student(("Rust", 3))
        self.assertEqual((st["proficiencies"]["SK001"], st["evidence"]["SK001"]), (0.6, 1))
        self.assertEqual([m["c1_name"] for m in st["skill_mapping"] if m["skill_id"] == "SK001"], ["(derived)"])
        self.assertEqual(len([m for m in self.student(("Python", 3), ("Go", 3))["skill_mapping"] if m["c1_name"] == "(derived)"]), 1)

    def test_partial_sets_nothing(self):
        st = self.student(("Postman", 5), ("Vue", 4), ("FastAPI", 5))
        self.assertEqual(st["proficiencies"], {})
        self.assertEqual({m["c1_name"]: m["related_skill_id"] for m in st["skill_mapping"]},
                         {"Postman": "SK021", "Vue": "SK004", "FastAPI": "SK002"})

    def test_warning_lists_only_unknown_skills(self):
        st = self.student(("Postman", 3), ("Go", 2), ("VS Code", 2), ("Express.js", 3))
        self.assertEqual([w for w in st["warnings"] if w.startswith("C1 skills not in")],
                         ["C1 skills not in the C4 catalogue: ['VS Code']"])
        self.assertFalse([w for w in self.student(("Postman", 3))["warnings"] if w.startswith("C1 skills not in")])

    def test_form_chip_and_proof_check_use_the_override(self):
        """service.assessment_skills ("In your CV") and service.cv_levels (proof check) go through C4Analyzer, so they
        follow rule 1 and ignore partial matches."""
        with patch.object(service, "engine", return_value=ENGINE), \
                patch.object(C4Analyzer, "cv_skill_levels", autospec=True, side_effect=C4Analyzer.cv_skill_levels) as spy:
            skills = [{"name": "HTML", "level": 2}, {"name": "Responsive design", "level": 3},
                      {"name": "Postman", "level": 5}, {"name": "Express.js", "level": 3}]
            self.assertEqual(service.cv_levels({"skills": skills}), {"SK017": 2.0, "SK020": 3.0})
            asked = {s["skill_id"]: s["in_cv"] for s in service.assessment_skills(SOFTWARE_DEVELOPERS, skills)}
            self.assertTrue(asked["SK017"])
            self.assertFalse(asked["SK021"])                    # Postman alone is not "In your CV" for REST API Design
            asked = {s["skill_id"]: s["in_cv"] for s in service.assessment_skills(
                SOFTWARE_DEVELOPERS, [{"name": "Responsive design", "level": 3}])}
            self.assertTrue(asked["SK017"])
            self.assertEqual(spy.call_count, 3)
        self.assertEqual(ENGINE.cv_skill_levels([{"name": "Responsive design", "level": 3}]), {"SK017": 3.0})
        self.assertEqual(ENGINE.cv_skill_levels([{"name": "Postman", "level": 5}, {"name": "Go", "level": 4}]), {})


@needs_models
class CvSkillAnalysisTests(unittest.TestCase):
    def analyze(self, skills, career_id=SOFTWARE_DEVELOPERS, ratings=None, engine=ENGINE):
        return engine.analyze_assessment(c1(*skills), form(career_id, ratings))

    @staticmethod
    def skill(out, name):
        return next(s for s in out["skill_gaps"]["skills"] if s["skill_name"] == name)

    def test_full_match_counts_as_cv_evidence(self):
        out = self.analyze([("Express.js", 3)], WEB_AND_NODE)
        node = self.skill(out, "Node.js")
        self.assertEqual((node["current_level"], node["evidence_source"], node["matched_from"]), (3, "CV", ["Express.js"]))
        self.assertNotIn("Express.js", out["inputs"]["cv_skills_not_in_catalogue"])

    def test_matched_from_follows_direct_evidence_wins(self):
        html = self.skill(self.analyze([("HTML", 2), ("CSS", 2), ("Responsive design", 3)]), "HTML and CSS")
        self.assertEqual((html["current_level"], html["matched_from"]), (2, []))
        html = self.skill(self.analyze([("Responsive design", 3)]), "HTML and CSS")
        self.assertEqual((html["current_level"], html["matched_from"]), (3, ["Responsive design"]))
        react = self.skill(self.analyze([("React", 2), ("Next.js", 4)]), "React")
        self.assertEqual((react["current_level"], react["matched_from"]), (2, []))
        react = self.skill(self.analyze([("Next.js", 3)]), "React")
        self.assertEqual((react["current_level"], react["matched_from"]), (3, ["Next.js"]))

    def test_partial_cannot_close_a_gap(self):
        """Postman 5 + a self-rating of 5 for REST API Design: still level 0 and 'Claimed - Not Verified', and every
        number (gaps, priorities, readiness, roadmap) is identical to the same CV without Postman."""
        ratings = {"SK021": 5, "SK017": 3}
        before = self.analyze([("Python", 3), ("HTML", 3)], ratings=ratings)
        after = self.analyze([("Python", 3), ("HTML", 3), ("Postman", 5)], ratings=ratings)
        rest = self.skill(after, "REST API Design")
        self.assertEqual((rest["current_level"], rest["status"], rest["related_in_cv"]), (0, "unverified", ["Postman"]))
        self.assertEqual(after["inputs"]["cv_skills_related"],
                         [{"name": "Postman", "skill_id": "SK021", "skill_name": "REST API Design"}])
        self.assertEqual(without(after, "related_in_cv", "cv_skills_related", "cv_skills_found"),
                         without(before, "related_in_cv", "cv_skills_related", "cv_skills_found"))

    def test_unknown_skills_stay_not_covered(self):
        out = self.analyze([("VS Code", 3), ("Redis", 2), ("Unknownium", 1), ("Python", 2)])
        self.assertEqual(out["inputs"]["cv_skills_not_in_catalogue"], ["VS Code", "Redis", "Unknownium"])
        self.assertEqual(out["inputs"]["cv_skills_related"], [])

    def test_no_change_for_cvs_without_table_skills(self):
        baseline = Baseline()
        cvs = [[("Python", 3), ("HTML", 2), ("CSS", 3), ("reactjs", 2), ("Git", 4), ("GitHub", 3), ("SQL", 2),
                ("Unknownium", 1), ("Java", 1)],
               [("JavaScript", 2), ("React", 4), ("Node.js", 3), ("MongoDB", 2), ("Docker", 1)],
               []]
        ratings = {"SK018": 5, "SK021": 4, "SK017": 2, "SK010": None}
        for skills in cvs:
            for career in (SOFTWARE_DEVELOPERS, QA_TESTERS):
                with self.subTest(skills=skills, career=career):
                    self.assertEqual(without(self.analyze(skills, career, ratings)),
                                     without(self.analyze(skills, career, ratings, engine=baseline)))


if __name__ == "__main__":
    unittest.main()
