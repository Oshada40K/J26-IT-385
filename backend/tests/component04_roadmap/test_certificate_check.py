# Owner: Dewmi - Component 04.
"""Commit 4: the system's certificate check (certificate_check.py). Every certificate (link or file) is "Uploaded, not
verified" and counts nothing until the student passes the check, a reviewer approves it, or Component 01 verifies it.
Needs FastAPI (run from backend/ with the project venv):
    .venv\\Scripts\\python -m unittest tests.component04_roadmap.test_certificate_check -v
"""
import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.component01_skill import repository as c1_repository
from app.component04_roadmap import certificate_check, curriculum, evidence_check, repository, service, tutor
from app.component04_roadmap.router import router

from .c3_stub import StubC03

SOFTWARE_DEVELOPERS = "15-1252.00"
# Angular has no lessons and none are planned (Kubernetes has had lessons since batch 5). If Angular ever gets curated
# lessons, these tests must switch to another skill without lessons, or the "no check" path is no longer tested.
JAVA, ANGULAR, DSA = "SK003", "SK019", "SK009"
BANK = curriculum.load()
PDF = b"%PDF-1.4\n% test certificate\n"
needs_models = unittest.skipUnless(service.engine().models_available(), "trained model files are not present")


def right(q):
    return q["answer"]


def wrong(q):
    return (q["answer"] + 1) % len(q["options"])


class CertificateRules(unittest.TestCase):
    """Rules that need no database or models."""

    def test_question_banks_are_curated_only(self):
        self.assertEqual(sorted(s for s in BANK if certificate_check.has_check(s)),
                         ["SK001", "SK002", "SK003", "SK004", "SK005", "SK008", "SK009", "SK010", "SK014", "SK015",
                          "SK017", "SK018", "SK021", "SK022", "SK026", "SK027", "SK028", "SK030", "SK031", "SK032",
                          "SK033", "SK047"])
        self.assertFalse(certificate_check.has_check(ANGULAR))
        self.assertEqual(len(service.engine().name), 85)

    def test_level_is_capped_at_3(self):
        self.assertEqual([certificate_check.level_for(s) for s in tutor.STAGES], [2.0, 3.0, 3.0])

    def test_scope_is_every_topic_up_to_the_stage(self):
        self.assertEqual([t["id"] for t in certificate_check.scope_topics(JAVA, "Beginner")], ["java-b1", "java-b2"])
        self.assertEqual([t["id"] for t in certificate_check.scope_topics(JAVA, "Intermediate")],
                         ["java-b1", "java-b2", "java-i1", "java-i2"])

    def test_a_revision_topic_never_jumps_ahead_of_an_earlier_unfinished_topic(self):
        topics = BANK[JAVA]
        place = dict(placed_stage="Beginner", target_stage="Advanced", checkpoint=None, checkpoint_topics=[])
        states = {t["id"]: "not_started" for t in topics}
        states["java-i1"] = "needs_revision"
        self.assertEqual(tutor.next_in_skill(topics, states, place)["topic_id"], "java-b1")
        states.update({"java-b1": "mastered", "java-b2": "mastered"})
        self.assertEqual(tutor.next_in_skill(topics, states, place)["kind"], "revision")

    def test_known_site_is_information_only(self):
        for url in ("https://www.credly.com/badges/1", "https://example.com/cert"):
            result = evidence_check.check("certificate_link", url, "Java")
            self.assertEqual((result["status"], result["provisional_level"]), ("pending", None))
            self.assertEqual(result["check_details"][1]["result"], "not_checked")


@needs_models
class CertificateCheckApi(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "c4.sqlite3"
        self.env = patch.dict(os.environ, {"C4_DATABASE_PATH": str(self.db),
                                           "SKILL_DATABASE_PATH": str(Path(self.temp.name) / "skills.sqlite3"),
                                           "C4_EVIDENCE_DIR": str(Path(self.temp.name) / "evidence")})
        self.env.start()
        for key in ("C1_EVIDENCE_ENDPOINT", "C4_LLM_API_KEY", "ANTHROPIC_API_KEY", "C4_TUTOR_RULES", "C4_ALLOW_REVIEW"):
            os.environ.pop(key, None)
        self.github = patch.object(evidence_check, "_github_get",
                                   side_effect=evidence_check.GitHubUnavailable("offline in tests"))
        self.github_get = self.github.start()
        self.c3 = StubC03().start()
        app = FastAPI()
        app.include_router(router)
        self.client = TestClient(app)

    def tearDown(self):
        self.c3.stop()
        self.github.stop()
        self.env.stop()
        self.temp.cleanup()

    # ---------------------------------------------------------------- helpers
    def student(self):
        """CV with Python 3/5 only; every skill rated 2/5, so Java is an ordinary gap with no placement check."""
        cv = [{"name": "Python", "level": 3, "confidence": "medium"}]
        session = c1_repository.create_candidate()
        c1_repository.save_assessment(session["candidate_id"], b"cv", {"skills": cv, "external_profiles": []})
        headers = {"Authorization": f"Bearer {session['access_token']}"}
        questions = self.client.post("/api/roadmap/assessment/questions", headers=headers,
                                     json={"career_id": SOFTWARE_DEVELOPERS, "c1_skills": cv}).json()["skills"]
        body = {"career_id": SOFTWARE_DEVELOPERS, "confidence": [{"skill_id": q["skill_id"], "rating": 2} for q in questions],
                "preferences": {"learning_methods": ["video_tutorials"], "weekly_hours": "4-6"},
                "experience": {"num_projects": 0, "num_certifications": 0, "num_internships": 0}}
        saved = self.client.post("/api/roadmap/assessment", headers=headers, json=body)
        self.assertEqual(saved.status_code, 201, saved.text)
        return session["candidate_id"], headers, saved.json()["assessment_id"]

    def certificate(self, headers, skill_id=JAVA, resource_id=None, link=None):
        data = {"skill_id": skill_id, "proof_type": "certificate_link" if link else "certificate_file"}
        if link:
            data["url"] = link
        if resource_id:
            data["resource_id"] = resource_id
        return self.client.post("/api/roadmap/evidence", headers=headers, data=data,
                                files=None if link else {"file": ("cert.pdf", PDF, "application/pdf")})

    def url(self, evidence_id):
        return f"/api/roadmap/evidence/{evidence_id}/certificate-check"

    def answers(self, skill_id, stage, wrong_topics=()):
        return {q["id"]: wrong(q) if t["id"] in wrong_topics else right(q)
                for t in certificate_check.scope_topics(skill_id, stage) for q in t["diagnostic"]}

    def java_level(self, analysis):
        return next(s for s in analysis["skill_gaps"]["skills"] if s["skill_id"] == JAVA)["current_level"]

    def analysis(self, aid, headers):
        return self.client.get(f"/api/roadmap/analysis/{aid}", headers=headers).json()

    def pass_quiz(self, aid, headers, topic_id):
        topic = next(t for t in BANK[JAVA] if t["id"] == topic_id)
        answers = {q["id"]: q["sample_answer"] if q["type"] == "short" else q["answer"] for q in topic["quiz"]}
        response = self.client.post(f"/api/roadmap/learning/{aid}/attempts", headers=headers,
                                    json={"skill_id": JAVA, "kind": "quiz", "topic_id": topic_id, "answers": answers})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["decision"]["case"], "advance")

    # ---------------------------------------------------------------- tests
    def test_passing_the_check_counts_and_updates_the_roadmap(self):
        candidate_id, headers, aid = self.student()
        before = self.analysis(aid, headers)
        self.assertEqual(self.java_level(before), 0)
        body = self.certificate(headers).json()
        self.assertEqual((body["usable_level"], body["certificate"]["check_stage"]), (None, "Beginner"))
        self.assertEqual(self.java_level(body["analysis"]), 0)                  # an unverified file never counts alone

        opened = self.client.get(self.url(body["evidence_id"]), headers=headers)
        self.assertEqual(opened.status_code, 200, opened.text)
        check = opened.json()
        self.assertEqual([t["topic_id"] for t in check["topics"]], ["java-b1", "java-b2"])
        self.assertEqual(len(check["questions"]), 4)
        self.assertFalse(any({"answer", "explanation"} & set(q) for q in check["questions"]))   # never the answers
        self.assertEqual(check["level_if_passed"], 2.0)

        done = self.client.post(self.url(body["evidence_id"]), headers=headers,
                                json={"answers": self.answers(JAVA, "Beginner")})
        self.assertEqual(done.status_code, 200, done.text)
        result = done.json()
        self.assertEqual((result["status"], result["usable_level"], result["certificate"]["state"]),
                         ("provisional", 2.0, "check_passed"))
        self.assertEqual(result["certificate"]["label"], "Uploaded, not verified")   # never claimed as verified
        self.assertTrue(result["check_result"]["passed"])
        self.assertFalse(any({"correct_answer", "explanation", "your_answer"} & set(r)
                             for r in result["check_result"]["results"]))
        message = result["check_result"]["message"]
        self.assertIn("What changed", message)
        self.assertIn("What did not change", message)
        self.assertIn("not verified", message)
        self.assertEqual(self.java_level(result["analysis"]), 2)
        self.assertIn("your Java level went from 0/5 to 2/5", message)
        self.assertEqual(service.evidence_summary(candidate_id)[JAVA]["source"], "Certificate (certificate check passed)")
        progress = repository.topic_progress(candidate_id, JAVA)
        self.assertEqual({progress[t]["state"] for t in ("java-b1", "java-b2")}, {"mastered"})
        self.assertEqual(self.client.get(self.url(body["evidence_id"]), headers=headers).status_code, 409)   # decided

    def test_check_level_is_capped_at_3_and_linked_course_sets_the_stage(self):
        _, headers, _ = self.student()
        advanced = next(c for c in certificate_check.linkable_courses(DSA) if c["level"] == "Advanced")
        body = self.certificate(headers, DSA, advanced["resource_id"]).json()
        self.assertEqual((body["certificate"]["check_stage"], body["certificate"]["level_if_passed"]), ("Advanced", 3.0))
        self.assertEqual(body["certificate"]["course"]["resource_id"], advanced["resource_id"])
        check = self.client.get(self.url(body["evidence_id"]), headers=headers).json()
        self.assertEqual({t["stage"] for t in check["topics"]}, {"Beginner", "Intermediate", "Advanced"})
        done = self.client.post(self.url(body["evidence_id"]), headers=headers,
                                json={"answers": self.answers(DSA, "Advanced")}).json()
        self.assertEqual(done["usable_level"], 3.0)                               # never above 3/5

    def test_certificate_for_an_unrelated_course_gives_nothing(self):
        _, headers, _ = self.student()
        python_course = certificate_check.linkable_courses("SK002")[0]["resource_id"]
        for resource_id, message in ((python_course, "This course is for Python, not Java"),
                                     ("RS00536", "Unknown course"),             # excluded: never linkable
                                     ("RS00011", "not a course or certification"),
                                     ("RS99999", "Unknown course")):
            response = self.certificate(headers, resource_id=resource_id)
            self.assertEqual(response.status_code, 400, resource_id)
            self.assertIn(message, response.json()["detail"])
        github = self.client.post("/api/roadmap/evidence", headers=headers,
                                  json={"skill_id": JAVA, "proof_type": "github", "url": "https://github.com/a/b",
                                        "resource_id": python_course})
        self.assertEqual(github.status_code, 400)
        self.assertIn("Only a certificate can be linked", github.json()["detail"])

    def test_ownership(self):
        _, headers, _ = self.student()
        _, other, _ = self.student()
        body = self.certificate(headers).json()
        url = self.url(body["evidence_id"])
        self.assertEqual(self.client.get(url).status_code, 401)
        self.assertEqual(self.client.get(url, headers=other).status_code, 403)
        self.assertEqual(self.client.post(url, headers=other, json={"answers": {}}).status_code, 403)
        self.assertEqual(self.client.get(self.url("missing"), headers=headers).status_code, 404)
        github = self.client.post("/api/roadmap/evidence", headers=headers,
                                  json={"skill_id": JAVA, "proof_type": "github", "url": "https://github.com/a/b"}).json()
        response = self.client.get(self.url(github["evidence_id"]), headers=headers)
        self.assertEqual(response.status_code, 400)
        self.assertIn("Only certificates", response.json()["detail"])

    def test_retry_is_locked_until_the_assigned_lessons_are_done(self):
        candidate_id, headers, aid = self.student()
        self.pass_quiz(aid, headers, "java-b1")                                  # java-b1 mastered before the check
        body = self.certificate(headers).json()
        url = self.url(body["evidence_id"])
        failed = self.client.post(url, headers=headers,
                                  json={"answers": self.answers(JAVA, "Beginner", wrong_topics=("java-b1", "java-b2"))})
        self.assertEqual(failed.status_code, 200, failed.text)
        result = failed.json()
        self.assertFalse(result["check_result"]["passed"])
        self.assertEqual((result["usable_level"], result["certificate"]["state"]), (None, "check_locked"))
        self.assertEqual(self.java_level(result["analysis"]), 0)
        self.assertIn("does not count", result["check_result"]["message"])
        self.assertEqual(result["check_result"]["assigned_lessons"], [t["title"] for t in BANK[JAVA][:2]])
        progress = repository.topic_progress(candidate_id, JAVA)
        self.assertEqual(progress["java-b1"]["state"], "mastered")              # a failed check never lowers lessons
        self.assertEqual((progress["java-b2"]["state"], progress["java-b2"]["source"], progress["java-b2"]["next_mode"]),
                         ("needs_revision", "certificate", "foundation"))

        # A second attempt right after the failure is refused with a clear message (opening and submitting).
        for response in (self.client.get(url, headers=headers),
                         self.client.post(url, headers=headers, json={"answers": self.answers(JAVA, "Beginner")})):
            self.assertEqual(response.status_code, 409)
            self.assertIn("locked until you finish the lessons", response.json()["detail"])
        # A new upload or deleting the certificate does not reset the lock (it is stored per student and skill).
        self.client.delete(f"/api/roadmap/evidence/{body['evidence_id']}", headers=headers)
        again = self.certificate(headers).json()
        url = self.url(again["evidence_id"])
        self.assertEqual((again["certificate"]["state"], again["certificate"]["can_take_check"]), ("check_locked", False))
        self.assertEqual(self.client.get(url, headers=headers).status_code, 409)

        # The plan sends the student to the assigned lesson; java-b1 must be passed again (it was missed in the check).
        plan = self.client.get(f"/api/roadmap/learning/{aid}", headers=headers).json()
        java = next(s for s in plan["skills"] if s["skill_id"] == JAVA)
        self.assertIn("certificate check", java["next"]["reason"])
        self.pass_quiz(aid, headers, "java-b2")
        self.assertEqual(self.client.get(url, headers=headers).status_code, 409)  # java-b1 still to pass again
        self.pass_quiz(aid, headers, "java-b1")
        opened = self.client.get(url, headers=headers)
        self.assertEqual(opened.status_code, 200, opened.text)
        passed = self.client.post(url, headers=headers, json={"answers": self.answers(JAVA, "Beginner")}).json()
        self.assertEqual(passed["usable_level"], 2.0)

    def test_skill_without_a_question_bank(self):
        candidate_id, headers, _ = self.student()
        # An AI-generated course with diagnostic questions is never used for a certificate check.
        repository.save_generated_curriculum(ANGULAR, "test", "test", [{"id": "ng-b1", "stage": "Beginner",
                                                    "diagnostic": [{"id": "ng-b1-d1", "type": "single", "prompt": "?",
                                                                    "options": ["a", "b"], "answer": 0}]}], "2026-01-01")
        body = self.certificate(headers, ANGULAR, link="https://www.credly.com/badges/angular").json()
        self.assertEqual((body["certificate"]["state"], body["certificate"]["label"], body["usable_level"]),
                         ("no_check", "No check available yet for this skill", None))
        self.assertIn("There is no check for Angular in C4 yet, so this certificate does not count on its own. It "
                      "still counts when a reviewer approves it, or when your updated CV in Component 01 shows the skill.",
                      body["status_reason"])
        self.assertIn("GitHub", body["status_reason"])
        response = self.client.get(self.url(body["evidence_id"]), headers=headers)
        self.assertEqual(response.status_code, 409)
        self.assertIn("There is no check for Angular", response.json()["detail"])
        self.assertIsNone(service.evidence_summary(candidate_id)[ANGULAR]["level"])
        # The reviewer path stays: approval still counts without the check, capped at 3/5.
        with patch.dict(os.environ, {"C4_ALLOW_REVIEW": "1"}):
            approved = self.client.post(f"/api/roadmap/evidence/{body['evidence_id']}/review",
                                        json={"decision": "approve"}).json()
        self.assertEqual((approved["certificate"]["state"], approved["usable_level"]), ("reviewer_approved", 3.0))
        self.assertEqual(service.evidence_summary(candidate_id)[ANGULAR]["source"], "Certificate (reviewer approved)")

    def test_old_rows_are_re_evaluated_without_changing_stored_values(self):
        candidate_id, headers, aid = self.student()
        old = [dict(evidence_id="old-link", type="certificate_link", proof_type="certificate_link",
                    url="https://www.credly.com/badges/java", status="provisional", provisional_level=3,
                    status_reason="Certificate link from a trusted provider (credly.com). Counts as level 3/5 until "
                                  "Component 01 confirms it."),
               dict(evidence_id="old-file", type="certificate_file", proof_type="certificate_file", url="",
                    status="pending", provisional_level=2, file_name="java.pdf",
                    status_reason="Certificate file received. Until then it counts as level 2/5.")]
        for row in old:
            repository.save_evidence(dict(row, candidate_id=candidate_id, skill_id=JAVA, submitted_at="2026-01-01T00:00:00+00:00",
                                          created_at="2026-01-01T00:00:00+00:00", cv_level_at_submission=0.0,
                                          check_details=[]))
        def stored():
            with closing(sqlite3.connect(self.db)) as db:
                return [tuple(r) for r in db.execute(
                    "SELECT evidence_id, status, provisional_level, status_reason, check_rule FROM c4_evidence ORDER BY id")]
        before = stored()
        self.assertIsNone(service.evidence_summary(candidate_id)[JAVA]["level"])
        self.assertEqual(self.java_level(self.analysis(aid, headers)), 0)        # 3/5 and 2/5 no longer count
        listed = {e["evidence_id"]: e for e in self.client.get(f"/api/roadmap/evidence/{candidate_id}", headers=headers).json()}
        self.assertEqual((listed["old-link"]["status"], listed["old-link"]["stored_status"]), ("pending", "provisional"))
        self.assertIn("used to count as level 3/5", listed["old-link"]["status_reason"])
        self.assertIn("used to count as level 2/5", listed["old-file"]["status_reason"])
        self.assertTrue(listed["old-file"]["certificate"]["legacy"])
        self.assertEqual(stored(), before)                                       # nothing rewritten on read
        # An old row can take the check like a new one (Beginner: no course is linked).
        done = self.client.post(self.url("old-link"), headers=headers, json={"answers": self.answers(JAVA, "Beginner")}).json()
        self.assertEqual(done["usable_level"], 2.0)
        self.assertEqual(stored()[0][:4], before[0][:4])                         # only the check result is added

    def test_github_proof_is_unchanged(self):
        _, headers, _ = self.student()
        body = self.client.post("/api/roadmap/evidence", headers=headers,
                                json={"skill_id": JAVA, "proof_type": "github", "url": "https://github.com/a/b"}).json()
        self.assertEqual((body["status"], body["status_reason"]), ("pending", evidence_check.REASON_UNREACHABLE))
        self.assertTrue(body["can_recheck"])
        self.assertIsNone(body.get("certificate"))
