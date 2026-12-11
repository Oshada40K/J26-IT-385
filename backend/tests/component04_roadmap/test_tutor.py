# Owner: Dewmi - Component 04.
"""Adaptive learning tutor: scenarios A-L (service level) plus curriculum and rule checks.

Run from backend/:  .venv\\Scripts\\python -m unittest tests.component04_roadmap.test_tutor -v
Uses a temporary database; Component 01 is replaced by a fake CV profile, and no AI provider is called.
"""
import inspect
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.component04_roadmap import curriculum, delivery, learning, lesson_provider, repository, service, tutor
from app.component04_roadmap.errors import LearningError

SOFTWARE_DEVELOPERS = "15-1252.00"
DATA_SCIENTISTS = "15-2051.00"
PF, GIT, PY = "SK001", "SK014", "SK002"
# Web and Digital Interface Designers needs Angular (SK019), which has no lessons and none are planned; it is used where
# a roadmap skill without curated lessons is needed. If Angular ever gets curated lessons, switch to another skill.
WEB_DESIGNERS, ANGULAR = "15-1255.00", "SK019"
BANK = curriculum.load()


def answers(questions, skill_id, wrong=()):
    """Correct answers taken from the server-side lesson bank, except the question ids in `wrong`."""
    full = {q["id"]: q for t in BANK[skill_id] for q in t["quiz"] + t["diagnostic"]}
    out = {}
    for pq in questions:
        q = full[pq["id"] if isinstance(pq, dict) else pq]
        right = q["id"] not in wrong
        if q["type"] == "single":
            out[q["id"]] = q["answer"] if right else next(i for i in range(len(q["options"])) if i != q["answer"])
        elif q["type"] == "multi":
            out[q["id"]] = q["answer"] if right else [i for i in range(len(q["options"])) if i not in q["answer"]][:1]
        else:
            out[q["id"]] = q["sample_answer"] if right else "no idea"
    return out


def topic(skill_id, topic_id):
    return next(t for t in BANK[skill_id] if t["id"] == topic_id)


class TutorScenarios(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"C4_DATABASE_PATH": str(Path(self.temp.name) / "c4.sqlite3"),
                                           "C4_EVIDENCE_DIR": str(Path(self.temp.name) / "evidence")})
        self.env.start()
        for key in ("C4_LLM_API_KEY", "ANTHROPIC_API_KEY", "C4_TUTOR_RULES", "C1_EVIDENCE_ENDPOINT"):
            os.environ.pop(key, None)
        self.cv = {}
        self.c1 = patch.object(service, "c1_profile", side_effect=lambda cid: {
            "candidate_id": cid, "skills": self.cv.get(cid, []), "assessment_id": f"cv-{cid}", "created_at": "2026-10-01"})
        self.c1.start()

    def tearDown(self):
        self.c1.stop()
        self.env.stop()
        self.temp.cleanup()

    def student(self, cid, cv, ratings, career=SOFTWARE_DEVELOPERS, projects=0, methods=("video_tutorials",)):
        self.cv[cid] = cv
        form = {"candidate_id": cid, "career_id": career,
                "confidence": [{"skill_id": s, "rating": r} for s, r in ratings.items()],
                "preferences": {"learning_methods": list(methods), "weekly_hours": "4-6", "weekly_study_hours": 5.0},
                "activity": {"num_projects": projects, "num_certifications": 0, "num_internships": 0}}
        repository.save({"assessment_id": f"a-{cid}", "candidate_id": cid, "career_id": career, "career_name": "",
                         "submitted_at": "2026-10-01T00:00:00+00:00", "previous_assessment_id": None,
                         "c1_assessment_id": f"cv-{cid}", "readiness_score": None, "form": form})
        return repository.get(f"a-{cid}")

    def skill(self, plan, skill_id):
        return next(s for s in plan["skills"] if s["skill_id"] == skill_id)

    def quiz(self, record, cid, skill_id, topic_id, wrong=()):
        lesson = learning.open_activity(record, cid, skill_id, topic_id)
        return learning.submit_attempt(record, cid, skill_id, "quiz", answers(lesson["quiz"], skill_id, wrong), topic_id)

    # A - a beginner starts at the first Beginner topic and gets a supported lesson
    def test_A_beginner_starts_at_the_beginning(self):
        rec = self.student("a", [], {PF: 1, GIT: 1})
        plan = learning.plan(rec, "a")
        self.assertEqual(plan["learner_profile"]["level"], "Novice")
        pf = self.skill(plan, PF)
        self.assertEqual(pf["placement"]["placed_stage"], "Beginner")
        self.assertIsNone(pf["placement"]["checkpoint"])
        self.assertEqual(plan["next_activity"]["topic_id"], "pf-b1")
        lesson = learning.open_activity(rec, "a", PF, "pf-b1")
        self.assertEqual(lesson["mode"], "foundation")                      # novice learners get step-by-step lessons
        part = next(s for s in lesson["sections"] if s["kind"] == "from_zero")
        self.assertFalse(part["collapsed"])                                # explained from zero, open by default
        self.assertTrue(part["text"] and part["items"])

    # B - evidence lets a student skip the basics, confirmed by a checkpoint diagnostic first
    def test_B_evidence_skips_basics_with_checkpoint(self):
        rec = self.student("b", [{"name": "Programming Fundamentals", "level": 3}], {PF: 3})
        pf = self.skill(learning.plan(rec, "b"), PF)
        self.assertEqual(pf["entry_stage"], "Intermediate")
        self.assertEqual(pf["placement"]["checkpoint"], "checkpoint")
        self.assertEqual(pf["next"]["kind"], "diagnostic")
        diag = learning.open_activity(rec, "b", PF, kind="diagnostic")
        self.assertTrue(all(t["stage"] == "Beginner" for t in diag["topics"]))
        out = learning.submit_attempt(rec, "b", PF, "diagnostic", answers(diag["questions"], PF), scope="checkpoint")
        self.assertEqual(out["decision"]["case"], "checkpoint_passed")
        pf = self.skill(out["plan"], PF)
        self.assertIsNone(pf["placement"]["checkpoint"])
        self.assertEqual(pf["next"]["topic_id"], "pf-i1")                   # continues at Intermediate

    # C - a failed checkpoint moves the start back to the weak stage (diagnostic decides, not the CV alone)
    def test_C_failed_checkpoint_lowers_the_start(self):
        rec = self.student("c", [{"name": "Programming Fundamentals", "level": 3}], {PF: 3})
        diag = learning.open_activity(rec, "c", PF, kind="diagnostic")
        out = learning.submit_attempt(rec, "c", PF, "diagnostic",
                                      answers(diag["questions"], PF, wrong=[q["id"] for q in diag["questions"]]),
                                      scope="checkpoint")
        pf = self.skill(out["plan"], PF)
        self.assertEqual(pf["placement"]["placed_stage"], "Beginner")
        self.assertIn(pf["next"]["kind"], ("revision", "lesson"))
        self.assertEqual(pf["next"]["topic_id"], "pf-b1")

    # D - a high quiz score masters the topic and advances
    def test_D_pass_advances(self):
        rec = self.student("d", [], {PF: 2})
        out = self.quiz(rec, "d", PF, "pf-b1")
        self.assertEqual(out["graded"]["score"], 1.0)
        self.assertEqual(out["decision"]["case"], "advance")
        self.assertEqual(repository.topic_progress("d", PF)["pf-b1"]["state"], "mastered")
        self.assertEqual(self.skill(out["plan"], PF)["next"]["topic_id"], "pf-b2")

    # Batch 1 of the "Lessons coming soon" skills: a Software Developers student with no CV evidence now gets curated
    # lessons (not self-study) for HTML and CSS, JavaScript and Java, up to the Advanced target the career needs
    def test_software_developer_without_cv_gets_html_js_and_java_lessons(self):
        rec = self.student("sd", [], {})
        plan = learning.plan(rec, "sd")
        for skill_id, first, count in (("SK017", "html-b1", 5), ("SK004", "js-b1", 5), ("SK003", "java-b1", 6)):
            s = self.skill(plan, skill_id)
            self.assertEqual(s["lessons"], "curated", skill_id)
            self.assertNotEqual(s["status"], "self_study", skill_id)
            self.assertEqual((s["entry_stage"], s["target_stage"]), ("Beginner", "Advanced"), skill_id)
            self.assertEqual(len(s["topics"]), count, skill_id)
            self.assertEqual(s["next"]["topic_id"], first, skill_id)
            lesson = learning.open_activity(rec, "sd", skill_id, first)
            self.assertIn("exercises", [sec["kind"] for sec in lesson["sections"]])
            out = self.quiz(rec, "sd", skill_id, first)
            self.assertEqual((out["graded"]["score"], out["decision"]["case"]), (1.0, "advance"), skill_id)
        self.assertEqual(self.skill(out["plan"], "SK003")["next"]["topic_id"], "java-b2")

    # E - a partial score gives targeted practice on the missed concepts
    def test_E_partial_score_targets_missed_concepts(self):
        rec = self.student("e", [], {PF: 2})
        quiz = topic(PF, "pf-b1")["quiz"]
        cut = max(1, round(len(quiz) * 0.34))                               # score between 0.5 and 0.8
        wrong = [q["id"] for q in quiz[:cut]]
        out = self.quiz(rec, "e", PF, "pf-b1", wrong=wrong)
        self.assertGreaterEqual(out["graded"]["score"], 0.5)
        self.assertLess(out["graded"]["score"], 0.8)
        self.assertEqual(out["decision"]["case"], "targeted_practice")
        self.assertTrue(out["decision"]["missed_concepts"])
        lesson = learning.open_activity(rec, "e", PF, "pf-b1")
        self.assertEqual(lesson["mode"], "focused")
        self.assertIn("focus", [s["kind"] for s in lesson["sections"]])

    # F - a low score re-teaches the topic step by step; feedback explains each answer after the attempt
    def test_F_low_score_reteaches_with_feedback(self):
        rec = self.student("f", [], {PF: 2})
        quiz = topic(PF, "pf-b1")["quiz"]
        out = self.quiz(rec, "f", PF, "pf-b1", wrong=[q["id"] for q in quiz])
        self.assertEqual(out["decision"]["case"], "reteach")
        self.assertEqual(out["decision"]["next_mode"], "foundation")
        self.assertTrue(all(r["explanation"] and not r["correct"] for r in out["graded"]["results"]))
        self.assertEqual(learning.open_activity(rec, "f", PF, "pf-b1")["mode"], "foundation")

    # G - repeated low scores on a later topic send the student back to its prerequisite
    def test_G_repeated_failure_goes_to_prerequisite(self):
        rec = self.student("g", [], {PF: 2})
        self.quiz(rec, "g", PF, "pf-b1")
        quiz = topic(PF, "pf-b2")["quiz"]
        all_wrong = [q["id"] for q in quiz]
        self.quiz(rec, "g", PF, "pf-b2", wrong=all_wrong)
        out = self.quiz(rec, "g", PF, "pf-b2", wrong=all_wrong)
        self.assertEqual(out["decision"]["case"], "prerequisite")
        self.assertEqual(out["decision"]["revisit_topic_id"], "pf-b1")
        self.assertTrue(out["decision"]["repeated_mistakes"])              # same concepts missed twice
        self.assertEqual(repository.topic_progress("g", PF)["pf-b1"]["state"], "needs_revision")
        nxt = self.skill(out["plan"], PF)["next"]
        self.assertEqual((nxt["kind"], nxt["topic_id"]), ("revision", "pf-b1"))

    # G2 - the revisited prerequisite opens in the version the decision chose (foundation), although its own saved
    # last_score is 1.0, and every message about it is true
    def test_prerequisite_revisit_opens_in_foundation(self):
        rec = self.student("g2", [], {PF: 2})
        self.quiz(rec, "g2", PF, "pf-b1")                                   # pf-b1 mastered with 3/3
        all_wrong = [q["id"] for q in topic(PF, "pf-b2")["quiz"]]
        self.quiz(rec, "g2", PF, "pf-b2", wrong=all_wrong)
        out = self.quiz(rec, "g2", PF, "pf-b2", wrong=all_wrong)
        self.assertEqual((out["decision"]["case"], out["decision"]["next_mode"]), ("prerequisite", "foundation"))
        self.assertNotIn("simpler explanation", out["decision"]["message"])
        row = repository.topic_progress("g2", PF)["pf-b1"]
        self.assertEqual((row["state"], row["next_mode"], row["last_score"]), ("needs_revision", "foundation", 1.0))
        nxt = self.skill(out["plan"], PF)["next"]
        self.assertEqual(nxt["reason"], "Revise 'Algorithms, variables and control flow': 'Functions and decomposition' builds on it, so it comes first.")
        lesson = learning.open_activity(rec, "g2", PF, "pf-b1")
        self.assertEqual(lesson["mode"], "foundation")                       # recomputing from 1.0 would give "focused"
        self.assertIn("Step-by-step version: you came back to this topic because a later topic in this skill builds on it.",
                      lesson["personalised"])

    # The stored decision is the single source of truth: it wins over recomputing from the saved score
    def test_stored_next_mode_wins_over_recomputing(self):
        rec = self.student("nm", [], {PF: 2})
        save = lambda **kw: repository.save_topic_progress("nm", PF, "pf-b1", "2026-11-28T00:00:00+00:00", "needs_revision",
                                                           attempts=1, source="quiz", **kw)
        for last, stored, expected in ((0.9, "foundation", "foundation"), (0.1, "focused", "focused"),
                                       (0.1, None, "foundation"), (0.6, None, "focused")):   # None: a row from before next_mode
            save(last_score=last, missed={"loops": 1}, next_mode=stored)
            self.assertEqual(learning.open_activity(rec, "nm", PF, "pf-b1")["mode"], expected, (last, stored))
        self.assertNotIn("requested", inspect.signature(tutor.lesson_mode).parameters)   # no client override left
        self.assertNotIn("mode", inspect.signature(learning.open_activity).parameters)

    # Reopening after a failed quiz gets the new version from the server (the frontend re-fetches it the same way)
    def test_reopening_after_a_failed_quiz_gets_the_new_version(self):
        rec = self.student("ro", [], {PF: 2})
        self.quiz(rec, "ro", PF, "pf-b1")
        self.quiz(rec, "ro", PF, "pf-b2")
        before = learning.open_activity(rec, "ro", PF, "pf-i1")              # Novice on an Intermediate topic: standard
        self.assertEqual(before["mode"], "standard")
        self.assertNotIn("focus", [s["kind"] for s in before["sections"]])
        out = self.quiz(rec, "ro", PF, "pf-i1", wrong=[q["id"] for q in topic(PF, "pf-i1")["quiz"]])
        self.assertEqual((out["decision"]["case"], out["decision"]["next_mode"]), ("reteach", "foundation"))
        after = learning.open_activity(rec, "ro", PF, "pf-i1")
        self.assertEqual(after["mode"], "foundation")
        kinds = [s["kind"] for s in after["sections"]]
        self.assertEqual(kinds[:3], ["objective", "focus", "main_idea"])     # the ideas you missed come first
        self.assertIn("Step-by-step again: your last score was low, so the ideas you missed come first.", after["personalised"])
        # The re-teach starts differently from the failed lesson (pf-i1 is a procedure topic: the worked example led)
        self.assertEqual((before["delivery"]["lead"], after["delivery"]["lead"]), ("worked_example", "video"))
        self.assertIn("Results: your last quiz score was below 50%, so this time the lesson starts with the video instead "
                      "of the worked example.", after["personalised"])
        self.assertEqual(learning.open_activity(rec, "ro", PF, "pf-i1")["delivery"]["lead"], "video")   # no flip on reopen

    # A failed checkpoint stores foundation for its weak topics, and the lesson says why
    def test_failed_checkpoint_topics_open_in_foundation(self):
        rec = self.student("ck", [{"name": "Programming Fundamentals", "level": 3}], {PF: 3})
        diag = learning.open_activity(rec, "ck", PF, kind="diagnostic")
        learning.submit_attempt(rec, "ck", PF, "diagnostic", answers(diag["questions"], PF, wrong=[q["id"] for q in diag["questions"]]),
                                scope="checkpoint")
        row = repository.topic_progress("ck", PF)["pf-b1"]
        self.assertEqual((row["state"], row["next_mode"], row["source"]), ("needs_revision", "foundation", "diagnostic"))
        lesson = learning.open_activity(rec, "ck", PF, "pf-b1")
        self.assertEqual(lesson["mode"], "foundation")
        self.assertIn("Step-by-step version: the quick check showed gaps in this topic.", lesson["personalised"])
        self.assertEqual(self.skill(learning.plan(rec, "ck"), PF)["next"]["reason"],
                         "Revise 'Algorithms, variables and control flow': the quick check showed gaps in this topic.")

    # H - mastering a stage becomes capped C4 evidence: the roadmap regenerates and readiness is recomputed
    def test_H_mastery_regenerates_roadmap_and_readiness(self):
        rec = self.student("h", [], {PF: 1})
        before = learning.plan(rec, "h")
        out = None
        for t in BANK[PF]:
            if t["stage"] == "Beginner":
                out = self.quiz(rec, "h", PF, t["id"])
        self.assertEqual(out["roadmap_update"]["demonstrated_level_after"], 2)
        self.assertTrue(out["roadmap_update"]["changed"])
        gap = next(s for s in out["analysis"]["skill_gaps"]["skills"] if s["skill_id"] == PF)
        self.assertEqual(gap["evidence_source"], service.TUTOR_SOURCE)
        self.assertEqual(gap["current_level"], 2)
        step = next(s for st in out["analysis"]["roadmap"]["stages"] for s in st["steps"] if s["skill_id"] == PF)
        self.assertEqual(step["entry_stage"], "Intermediate")
        self.assertGreaterEqual(out["roadmap_update"]["readiness_after"], before["readiness"]["score"])
        kinds = [e["kind"] for e in repository.learning_events("h")]
        self.assertIn("roadmap_regenerated", kinds)

    # I - the tutor can never add more than the cap (3/5), whatever is mastered
    def test_I_tutor_evidence_is_capped(self):
        with patch.dict(os.environ, {"C4_TUTOR_RULES": json.dumps({"tutor_level_cap": 3})}):
            states = {t["id"]: "mastered" for t in BANK[PF]}
            self.assertEqual(tutor.demonstrated_level(BANK[PF], states, tutor.rules()), 3)
        evidence = {}
        repository.save_skill_learning("i", PF, "2026-10-01", demonstrated_level=5)
        merged = service.merge_tutor_evidence(evidence, "i")
        self.assertEqual(merged[PF]["level"], 3)
        self.assertEqual(merged[PF]["status"], "provisional")
        stronger = service.merge_tutor_evidence({PF: {"status": "verified", "level": 4, "source": "Component 01 (verified)"}}, "i")
        self.assertEqual(stronger[PF]["level"], 4)                         # stronger proof is never replaced

    # Lesson evidence below the CV level adds nothing and shows no "provisionally verified" badge
    def test_lesson_evidence_below_cv_level_is_ignored(self):
        rec = self.student("cv3", [{"name": "Programming Fundamentals", "level": 3}], {PF: 3})
        repository.save_skill_learning("cv3", PF, "2026-10-01", demonstrated_level=2)
        gap = next(s for s in service.analysis(rec)["skill_gaps"]["skills"] if s["skill_id"] == PF)
        self.assertEqual(gap["evidence_status"], "none")
        self.assertEqual(gap["current_level"], 3)

    # Lessons open in order: later topics stay locked until the earlier ones are done (also enforced on the server)
    def test_lessons_are_locked_until_earlier_topics_are_done(self):
        rec = self.student("lk", [{"name": "Programming Fundamentals", "level": 3}], {PF: 3})
        pf = self.skill(learning.plan(rec, "lk"), PF)
        self.assertTrue(all(t["locked"] for t in pf["topics"]))          # checkpoint pending: take the check first
        with self.assertRaises(LearningError) as ctx:
            learning.open_activity(rec, "lk", PF, "pf-a1")
        self.assertEqual(ctx.exception.status_code, 409)
        diag = learning.open_activity(rec, "lk", PF, kind="diagnostic")    # fail the checkpoint -> back to Beginner
        learning.submit_attempt(rec, "lk", PF, "diagnostic",
                                answers(diag["questions"], PF, wrong=[q["id"] for q in diag["questions"]]), scope="checkpoint")
        locks = {t["topic_id"]: t["locked"] for t in self.skill(learning.plan(rec, "lk"), PF)["topics"]}
        self.assertFalse(locks["pf-b1"])
        self.assertTrue(locks["pf-i1"] and locks["pf-a1"])
        for kind, call in (("lesson", lambda: learning.open_activity(rec, "lk", PF, "pf-a1")),
                           ("quiz", lambda: learning.submit_attempt(rec, "lk", PF, "quiz", {}, "pf-i1")),
                           ("test_out", lambda: learning.open_activity(rec, "lk", PF, "pf-i1", "diagnostic", scope="test_out"))):
            with self.assertRaises(LearningError, msg=kind) as ctx:
                call()
            self.assertEqual(ctx.exception.status_code, 409)
        self.quiz(rec, "lk", PF, "pf-b1")                                   # mastered -> stays open for review
        self.assertEqual(learning.open_activity(rec, "lk", PF, "pf-b1")["why_now"], "You are reviewing this topic.")

    # An assessment submitted before the CV upload (no candidate) gets a clear "submit again" message, not "forbidden"
    def test_assessment_without_cv_explains_how_to_unlock_lessons(self):
        rec = self.student("nocv", [], {PF: 2})
        rec = dict(rec, candidate_id=None)
        with self.assertRaises(LearningError) as ctx:
            learning.plan(rec, "nocv")
        self.assertEqual(ctx.exception.status_code, 409)
        self.assertIn("Submit the assessment again", str(ctx.exception))

    # J - a claimed skill (rated 5/5, nothing in the CV) is checked before teaching; a confirmed claim is recorded
    def test_J_claimed_skill_gets_a_claim_check(self):
        rec = self.student("j", [], {GIT: 5})
        git = self.skill(learning.plan(rec, "j"), GIT)
        self.assertEqual(git["roadmap_status"], "unverified")
        self.assertEqual(git["placement"]["checkpoint"], "claim")
        diag = learning.open_activity(rec, "j", GIT, kind="diagnostic")
        out = learning.submit_attempt(rec, "j", GIT, "diagnostic", answers(diag["questions"], GIT), scope="claim")
        self.assertEqual(out["decision"]["mismatch"], "supported")
        self.assertEqual(repository.skill_learning("j")[GIT]["checkpoint"], "passed")

    # K - questions never include answers before an attempt, and progress is private
    def test_K_answers_hidden_and_ownership(self):
        rec = self.student("k", [], {PF: 2})
        lesson = learning.open_activity(rec, "k", PF, "pf-b1")
        for q in lesson["quiz"]:
            self.assertFalse({"answer", "explanation", "why_wrong", "sample_answer"} & set(q))
        diag = learning.open_activity(self.student("k2", [{"name": "Programming Fundamentals", "level": 3}], {PF: 3}),
                                      "k2", PF, kind="diagnostic")
        for q in diag["questions"]:
            self.assertNotIn("answer", q)
        with self.assertRaises(LearningError) as ctx:
            learning.plan(rec, "someone-else")
        self.assertEqual(ctx.exception.status_code, 403)
        with self.assertRaises(LearningError) as ctx:
            learning.plan(rec, None)
        self.assertEqual(ctx.exception.status_code, 401)
        with self.assertRaises(LearningError):
            learning.history(rec, "someone-else")

    # L - optional AI: without a key the tutor says so honestly; invalid AI output is rejected, valid output is saved
    def test_L_ai_lessons_are_optional_and_validated(self):
        rec = self.student("l", [], {PF: 2}, career=WEB_DESIGNERS)   # Software Developers is fully curated since batch 5
        plan = learning.plan(rec, "l")
        self.assertFalse(plan["ai"]["configured"])
        other = self.skill(plan, ANGULAR)
        self.assertNotIn(ANGULAR, BANK)
        self.assertIsNone(other["lessons"])
        self.assertEqual(other["status"], "self_study")
        with self.assertRaises(LearningError) as ctx:
            learning.generate_lessons(rec, "l", other["skill_id"])
        self.assertEqual(ctx.exception.status_code, 503)
        with patch.dict(os.environ, {"C4_LLM_API_KEY": "test-key-not-real"}):
            with patch.object(lesson_provider, "call_model", return_value='[{"id": "x", "title": "broken"}]'):
                with self.assertRaises(LearningError):
                    learning.generate_lessons(rec, "l", other["skill_id"])
            valid = [dict(t, id=f"ai-{t['id']}", requires=[f"ai-{r}" for r in t["requires"]],
                          quiz=[dict(q, id=f"ai-{q['id']}") for q in t["quiz"]],
                          diagnostic=[dict(q, id=f"ai-{q['id']}") for q in t["diagnostic"]],
                          exercises=[dict(e, id=f"ai-{e['id']}") for e in t["exercises"]]) for t in BANK[GIT]]
            with patch.object(lesson_provider, "call_model", return_value=json.dumps(valid)):
                plan = learning.generate_lessons(rec, "l", other["skill_id"])
        self.assertEqual(self.skill(plan, other["skill_id"])["lessons"], "ai")
        lesson = learning.open_activity(rec, "l", other["skill_id"], valid[0]["id"])
        self.assertTrue(lesson["ai_generated"])

    # Practical self-checks are recorded as practice, never as mastery or evidence
    def test_practical_self_check_is_not_evidence(self):
        rec = self.student("p", [], {PF: 2})
        out = learning.submit_attempt(rec, "p", PF, "practical", {"rubric": [0, 1, 2]}, "pf-b1")
        self.assertEqual(out["decision"]["case"], "practical_recorded")
        self.assertNotEqual((repository.topic_progress("p", PF).get("pf-b1") or {}).get("state"), "mastered")
        self.assertEqual(out["roadmap_update"]["demonstrated_level_after"], 0)

    # Opening a lesson is recorded as "learning" but never counts as evidence
    def test_opening_a_lesson_is_not_evidence(self):
        rec = self.student("o", [], {PF: 2})
        learning.open_activity(rec, "o", PF, "pf-b1")
        self.assertEqual(repository.topic_progress("o", PF)["pf-b1"]["state"], "learning")
        self.assertEqual(repository.skill_learning("o"), {})

    # History is preserved when the CV (profile) changes and the roadmap is regenerated
    def test_profile_change_keeps_history(self):
        rec = self.student("x", [], {PF: 2})
        self.quiz(rec, "x", PF, "pf-b1")
        self.cv["x"] = [{"name": "Programming Fundamentals", "level": 4}]  # a new CV in Component 01
        plan = learning.plan(rec, "x")
        self.assertEqual(learning.history(rec, "x")["attempts"][0]["topic_id"], "pf-b1")
        pf = next((s for s in plan["skills"] if s["skill_id"] == PF), None)
        if pf:                                                              # still a gap: now starts higher
            self.assertEqual(pf["entry_stage"], "Advanced")

    # Lessons follow the lecture-notes layout and are arranged by the student's own preferences
    # Rewritten for system-decided delivery (was: preferences arrange the lesson). The lecture-notes layout is kept, and
    # two preferences (video, hands-on) do not change the lead of a syntax topic: the system's worked example still leads.
    def test_lesson_layout_and_preferences(self):
        rec = self.student("pref", [], {PF: 1}, methods=("video_tutorials", "hands_on_projects"))
        lesson = learning.open_activity(rec, "pref", PF, "pf-b1")
        kinds = [s["kind"] for s in lesson["sections"]]
        for kind in ("main_idea", "from_zero", "key_ideas", "memory_trick", "career_hack", "mistakes", "summary", "recall", "next"):
            self.assertIn(kind, kinds)
        self.assertLess(kinds.index("main_idea"), kinds.index("from_zero"))
        # syntax, Novice + Beginner: worked 2+1 = 3 ties interactive 3 -> tie order -> worked example; video 1+1, hands-on 1+1
        self.assertEqual(lesson["delivery"]["order"], ["worked_example", "interactive", "video", "guided_walkthrough", "hands_on",
                                                     "study_with_others", "course"])
        self.assertEqual(lesson["delivery"]["lead"], "worked_example")
        self.assertLess(kinds.index("practice"), kinds.index("summary"))
        notes = lesson["personalised"]
        self.assertEqual(notes[0], "Step-by-step version: your learner profile is Novice.")
        self.assertEqual(notes[1], "Starts with: the worked example.")
        self.assertIn("Preference: your preference for video tutorials and hands-on projects was also considered.", notes)
        self.assertFalse(any("tipped" in n for n in notes))
        self.assertEqual((lesson["topic_number"], lesson["topic_total"]), (1, len(BANK[PF])))
        recall = next(s for s in lesson["sections"] if s["kind"] == "recall")
        self.assertTrue(all(r["q"] and r["a"] for r in recall["recall"]))
        reader = self.student("read", [], {PF: 1}, methods=("reading",))
        kinds = [s["kind"] for s in learning.open_activity(reader, "read", PF, "pf-b1")["sections"]]
        self.assertNotIn("watch_first", kinds)                       # the topic has a curated video
        self.assertNotIn("read_more", kinds)                         # the reading checkbox does not add reading

    # Career-specific examples: the same topic uses a data example for a data career
    def test_career_specific_examples(self):
        rec = self.student("ds", [], {PY: 2}, career=DATA_SCIENTISTS)
        plan = learning.plan(rec, "ds")
        py = next((s for s in plan["skills"] if s["skill_id"] == PY), None)
        if py is None:
            self.skipTest("Python is not in this career's roadmap")
        lesson = learning.open_activity(rec, "ds", PY, "py-b1")
        career = next(s for s in lesson["sections"] if s["kind"] == "career")
        self.assertEqual(career["text"], topic(PY, "py-b1")["career_examples"]["data"])

    # Rewritten tests (were: the preference arranges the lesson). They check the system's delivery decision instead.
    # pf-b1 is a syntax topic; these students are Novices at Beginner entry, so before preferences the system scores
    # video 1, worked_example 2+1, interactive 3, hands_on 1 (no extra reading on a first visit of a syntax topic).
    def zone(self, lesson):
        """The delivery formats in the order they appear in the lesson, and that order is the plan's order."""
        formats = [s["format"] for s in lesson["sections"] if s.get("format")]
        self.assertEqual(formats, lesson["delivery"]["order"])
        self.assertEqual([s["format"] for s in lesson["sections"] if s.get("lead")], [formats[0]])
        kinds = [s["kind"] for s in lesson["sections"]]
        first = min(kinds.index(s["kind"]) for s in lesson["sections"] if s.get("format"))
        self.assertGreater(first, kinds.index("explanation"))           # "How it works" always comes before every format
        return formats

    # A video preference cannot beat the topic: on a syntax topic the worked example still leads and the video stays in
    # the lesson. On a concept topic, where the video fits as well as the worked example, the same preference tips it.
    def test_curated_video_first_for_video_learners(self):
        rec = self.student("vid", [], {PF: 1}, methods=("video_tutorials",))
        lesson = learning.open_activity(rec, "vid", PF, "pf-b1")
        self.assertEqual(self.zone(lesson), ["worked_example", "interactive", "video", "guided_walkthrough", "study_with_others", "course", "hands_on"])
        kinds = [s["kind"] for s in lesson["sections"]]
        expected = topic(PF, "pf-b1")["video"]
        self.assertEqual(kinds.count("video"), 1)
        self.assertNotIn("watch_first", kinds)
        self.assertEqual(next(s for s in lesson["sections"] if s["kind"] == "video")["video"], expected)
        self.assertIn("Preference: your preference for video tutorials was also considered.", lesson["personalised"])
        concept = delivery.choose_delivery(topic(PF, "pf-a1"), {}, dict(level="Novice", entry_stage="Beginner"),
                                           ["video_tutorials"], available=["video", "worked_example", "interactive", "hands_on"])
        self.assertEqual((concept["lead"], concept["lead_without_preference"]), ("video", "worked_example"))
        self.assertIn("Preference: your preference for video tutorials tipped the balance: without it, the lesson would "
                      "start with the worked example.", concept["reasons"])

    # Without a format the lesson can offer, the preference changes nothing, and the lesson says so honestly
    def test_curated_video_after_explanation_for_other_learners(self):
        rec = self.student("rd", [], {PF: 1}, methods=("reading",))
        lesson = learning.open_activity(rec, "rd", PF, "pf-b1")
        self.assertEqual(self.zone(lesson), ["worked_example", "interactive", "guided_walkthrough", "video", "study_with_others", "course", "hands_on"])
        kinds = [s["kind"] for s in lesson["sections"]]
        expected = topic(PF, "pf-b1")["video"]
        section = next(s for s in lesson["sections"] if s["kind"] == "video")
        self.assertEqual(section["title"], f"Watch: {expected['title']}")
        self.assertEqual(section["note"], f"Video from YouTube ({expected['channel']}), chosen by the lesson author. Not produced by CareerNova.")
        self.assertNotIn("watch_first", kinds)
        self.assertNotIn("read_more", kinds)
        self.assertIn("Preference: your preference for reading documentation and books was considered, but this lesson "
                      "has no extra reading.", lesson["personalised"])

    # A dataset video is added by the system's rule, not the checkbox: a syntax topic without a curated video gets
    # none on a first visit even for a video lover, and gets one (at or below its stage) when it is re-taught
    def test_dataset_video_only_without_a_curated_video(self):
        rec = self.student("ds-vid", [], {PF: 1}, methods=("video_tutorials",))
        no_videos = {skill: [{k: v for k, v in t.items() if k != "video"} for t in topics] for skill, topics in BANK.items()}
        dataset_video = dict(title="Dataset video", type="video", level="Beginner", url="https://example.com/v")
        calls = []
        def level_resource(skill_id, resource_type, stage, direction):
            calls.append((resource_type, stage, direction))
            return (dataset_video, "Beginner") if resource_type == "video" else (None, None)
        with patch.object(learning, "bank", return_value=no_videos), \
                patch.object(service.engine(), "level_resource", side_effect=level_resource):
            first = learning.open_activity(rec, "ds-vid", PF, "pf-b1")
            self.assertNotIn("video", self.zone(first))
            self.assertEqual(calls, [("course", "Beginner", "at")])        # only the course lookup; no video asked for
            self.assertIn("Topic: this topic is about writing code (syntax), so the interactive exercises fit it best.",
                          first["personalised"])
            self.assertIn("Preference: your preference for video tutorials was considered, but this lesson has no video.",
                          first["personalised"])
            self.quiz(rec, "ds-vid", PF, "pf-b1", wrong=[q["id"] for q in topic(PF, "pf-b1")["quiz"]])
            again = learning.open_activity(rec, "ds-vid", PF, "pf-b1")
        self.assertIn(("video", "Beginner", "down"), calls)                # re-teach: at or below the topic's stage
        self.assertIn("video", self.zone(again))
        self.assertEqual(next(s for s in again["sections"] if s["kind"] == "watch_first")["resource"], dataset_video)
        self.assertIn(dataset_video, again["supplementary_resources"])     # also listed in "More resources"
        self.assertIn("Extra video: this topic has no curated video, so a beginner-level video from the dataset was added.",
                      again["personalised"])

    # ---------------------------------------------------------------- interactive exercises (practice only)
    def lesson_kinds(self, cid, methods, topic_id="pf-b1"):
        rec = self.student(cid, [], {PF: 1}, methods=methods)
        lesson = learning.open_activity(rec, cid, PF, topic_id)
        kinds = [s["kind"] for s in lesson["sections"]]
        return rec, lesson, self.without_foundation_mistakes(lesson, kinds)

    def without_foundation_mistakes(self, lesson, kinds):
        """These students are Novices, so the system gives the foundation version, which places "Common mistakes"
        directly before the first practice part. That rule is checked here; the order tests compare the other parts."""
        self.assertEqual(lesson["mode"], "foundation")
        first_practice = min(kinds.index(k) for k in tutor.PRACTICE_KINDS if k in kinds)
        self.assertEqual(kinds.index("mistakes"), first_practice - 1)
        return [k for k in kinds if k != "mistakes"]

    # An interactive preference may break a tie: worked example 3 and interactive 3 tie for this student, so the
    # preference (+1) decides, and the lesson says so; the exercises keep the foundation order
    def test_interactive_learner_gets_exercises_after_how_it_works(self):
        _, lesson, kinds = self.lesson_kinds("ix", ("interactive_exercises",))
        self.assertEqual(self.zone(lesson), ["interactive", "worked_example", "guided_walkthrough", "video", "study_with_others", "course", "hands_on"])
        self.assertEqual(kinds.count("exercises"), 1)
        self.assertEqual(kinds.index("exercises"), kinds.index("explanation") + 1)
        self.assertIn("Preference: your preference for interactive coding exercises tipped the balance: without it, the "
                      "lesson would start with the worked example.", lesson["personalised"])
        section = next(s for s in lesson["sections"] if s["kind"] == "exercises")
        self.assertTrue(section["lead"])
        self.assertEqual(section["title"], "Practice: interactive exercises")
        foundation_order = sorted(topic(PF, "pf-b1")["exercises"], key=lambda e: tutor.FOUNDATION_EXERCISE_ORDER.index(e["type"]))
        self.assertEqual([e["id"] for e in section["exercises"]], [e["id"] for e in foundation_order])

    # Without an interactive preference the system's lead (worked example) stays; other preferences only reorder the
    # formats behind it, within one point
    def test_other_learners_get_exercises_after_the_worked_example(self):
        expected = {("reading",): ["worked_example", "interactive", "guided_walkthrough", "video", "study_with_others", "course", "hands_on"],
                    ("hands_on_projects",): ["worked_example", "interactive", "guided_walkthrough", "hands_on", "video", "study_with_others", "course"],
                    ("video_tutorials",): ["worked_example", "interactive", "video", "guided_walkthrough", "study_with_others", "course", "hands_on"]}
        for cid, methods in (("rx", ("reading",)), ("hx", ("hands_on_projects",)), ("vx", ("video_tutorials",))):
            _, lesson, kinds = self.lesson_kinds(cid, methods)
            self.assertEqual(self.zone(lesson), expected[methods], methods)
            self.assertEqual(kinds.index("exercises"), kinds.index("worked_example") + 1, methods)
            self.assertFalse(any("tipped" in n for n in lesson["personalised"]), methods)
            self.assertEqual(lesson["personalised"][1], "Starts with: the worked example.", methods)

    # Dewmi's own case: video tutorials AND interactive exercises. Interactive tips the tie; video is considered
    def test_video_and_interactive_learner(self):
        _, lesson, kinds = self.lesson_kinds("vix", ("video_tutorials", "interactive_exercises"))
        self.assertEqual(self.zone(lesson), ["interactive", "worked_example", "video", "guided_walkthrough", "study_with_others", "course", "hands_on"])
        notes = lesson["personalised"]
        self.assertIn("Preference: your preference for interactive coding exercises tipped the balance: without it, the "
                      "lesson would start with the worked example.", notes)
        self.assertIn("Preference: your preference for video tutorials was also considered.", notes)
        self.assertEqual(kinds.count("video"), 1)
        self.assertEqual(kinds.count("exercises"), 1)

    # Extra reading is added by the system's rule: not on a first visit of a syntax topic (even for a reader), but on
    # a re-teach, from a document at or below the topic's stage
    def test_interactive_and_reading_learner(self):
        docs = dict(title="Docs", type="documentation", level="Beginner", url="https://example.com/d")
        rec = self.student("irx", [], {PF: 1}, methods=("reading", "interactive_exercises"))
        calls = []
        def level_resource(skill_id, resource_type, stage, direction):
            calls.append((resource_type, stage, direction))
            return (docs, "Beginner") if resource_type == "documentation" else (None, None)
        with patch.object(service.engine(), "level_resource", side_effect=level_resource):
            first = learning.open_activity(rec, "irx", PF, "pf-b1")
            self.assertNotIn("reading", self.zone(first))
            self.assertEqual(calls, [("course", "Beginner", "at")])        # no reading asked for on a first visit
            self.quiz(rec, "irx", PF, "pf-b1", wrong=[q["id"] for q in topic(PF, "pf-b1")["quiz"]])
            again = learning.open_activity(rec, "irx", PF, "pf-b1")
        self.assertEqual(calls, [("course", "Beginner", "at"), ("course", "Beginner", "at"),    # 2nd: quiz() opens it again
                                 ("documentation", "Beginner", "down"), ("course", "Beginner", "down")])
        formats = self.zone(again)
        self.assertIn("reading", formats)
        self.assertEqual(next(s for s in again["sections"] if s["kind"] == "read_more")["resource"], docs)
        self.assertIn("Extra reading: a second explanation in other words was added for this re-teach (beginner level).",
                      again["personalised"])
        self.assertIn(docs, again["supplementary_resources"])

    # Answers, explanations and fixed lines are never sent with the lesson; order_steps lines arrive shuffled
    def test_exercise_answers_not_sent_before_an_attempt(self):
        for sid, topics in BANK.items():
            for t in topics:
                section = next(s for s in tutor.compose_lesson(t, "standard", "software")["sections"] if s["kind"] == "exercises")
                full = {e["id"]: e for e in t["exercises"]}
                for pub in section["exercises"]:
                    self.assertFalse(set(tutor.EXERCISE_SECRET_KEYS) & set(pub), pub["id"])
                    if pub["type"] == "order_steps":
                        self.assertNotEqual(pub["lines"], full[pub["id"]]["lines"], pub["id"])
                        self.assertEqual(sorted(pub["lines"]), sorted(full[pub["id"]]["lines"]))
        _, lesson, _ = self.lesson_kinds("hide", ("interactive_exercises",))
        sent = json.dumps(lesson)
        for e in topic(PF, "pf-b1")["exercises"]:
            self.assertNotIn(e["explanation"], sent)

    # Checks, wrong answers and reveals are stored for history but never change progress, evidence or readiness
    def test_exercise_attempts_are_practice_only(self):
        rec = self.student("prx", [], {PF: 2}, methods=("interactive_exercises",))
        learning.open_activity(rec, "prx", PF, "pf-b1")
        before = dict(progress=repository.topic_progress("prx"), skills=repository.skill_learning("prx"),
                      events=repository.learning_events("prx", limit=500), analysis=service.analysis(rec)["readiness"],
                      plan=self.skill(learning.plan(rec, "prx"), PF))
        e1, e2, e3 = topic(PF, "pf-b1")["exercises"]
        wrong = learning.check_exercise(rec, "prx", PF, "pf-b1", e1["id"], (e1["answer"] + 1) % len(e1["options"]))
        self.assertEqual((wrong["correct"], wrong["attempt_number"], wrong["practice_only"]), (False, 1, True))
        self.assertTrue(wrong["can_reveal"])
        self.assertFalse({"explanation", "correct_answer"} & set(wrong))                 # wrong: "Not quite" only
        right = learning.check_exercise(rec, "prx", PF, "pf-b1", e1["id"], e1["answer"])
        self.assertEqual((right["correct"], right["attempt_number"], right["solved_without_reveal"]), (True, 2, True))
        self.assertEqual(right["explanation"], e1["explanation"])
        self.assertEqual(right["correct_answer"], e1["options"][e1["answer"]])
        shown = learning.check_exercise(rec, "prx", PF, "pf-b1", e2["id"], reveal=True)
        self.assertEqual((shown["correct"], shown["revealed"], shown["attempt_number"]), (None, True, 0))
        self.assertEqual(shown["correct_answer"], e2["answers"][0])
        after_reveal = learning.check_exercise(rec, "prx", PF, "pf-b1", e2["id"], e2["answers"][0])
        self.assertEqual((after_reveal["correct"], after_reveal["attempt_number"]), (True, 1))
        self.assertTrue(after_reveal["revealed_before"])
        self.assertFalse(after_reveal["solved_without_reveal"])
        for _ in range(5):                                                               # repeated practice
            learning.check_exercise(rec, "prx", PF, "pf-b1", e3["id"], e3["answer"])
        after = dict(progress=repository.topic_progress("prx"), skills=repository.skill_learning("prx"),
                     events=repository.learning_events("prx", limit=500), analysis=service.analysis(rec)["readiness"],
                     plan=self.skill(learning.plan(rec, "prx"), PF))
        self.assertEqual(after, before)
        self.assertEqual(after["progress"][PF]["pf-b1"]["state"], "learning")
        self.assertEqual(after["plan"]["demonstrated_level"], 0)
        hist = learning.history(rec, "prx")
        self.assertEqual(hist["attempts"], [])                                           # quiz history is not crowded
        self.assertEqual(len(hist["exercise_attempts"]), 9)
        self.assertTrue(all(a["kind"] == "exercise" for a in hist["exercise_attempts"]))
        self.assertEqual(hist["exercise_summary"], dict(tried=3, checks=8, solved=3, solved_without_reveal=2, revealed=1))
        stored = hist["exercise_attempts"][-1]                                           # oldest first at the end
        self.assertEqual(stored["answers"], dict(exercise_id=e1["id"], answer=(e1["answer"] + 1) % len(e1["options"]),
                                                 reveal=False))
        self.assertEqual(stored["score"], 0.0)

    def test_exercise_check_ownership_and_errors(self):
        rec = self.student("own", [], {PF: 2})
        ex = topic(PF, "pf-b1")["exercises"][0]
        for owner, status in (("someone-else", 403), (None, 401)):
            with self.assertRaises(LearningError) as ctx:
                learning.check_exercise(rec, owner, PF, "pf-b1", ex["id"], 0)
            self.assertEqual(ctx.exception.status_code, status)
        for args, status in (((PF, "pf-b1", "pf-b1-e9", 0), 404), ((PF, "nope", ex["id"], 0), 404),
                             (("SK999", "pf-b1", ex["id"], 0), 404), ((PF, "pf-b1", ex["id"], None), 400),
                             ((PF, "pf-b1", ex["id"], 99), 400), ((PF, "pf-b1", ex["id"], "text"), 400)):
            with self.assertRaises(LearningError) as ctx:
                learning.check_exercise(rec, "own", *args)
            self.assertEqual(ctx.exception.status_code, status, args)
        self.assertEqual(repository.attempts_for("own", kind="exercise"), [])


class ModelLoading(unittest.TestCase):
    # Page load sends the analysis and the lesson plan at the same time; the second must not see half-loaded models.
    def test_concurrent_first_requests_wait_for_all_models(self):
        import threading
        import time
        from app.component04_roadmap.analysis import C4Analyzer
        engine = C4Analyzer()
        real_load = engine.load_models

        def slow_load(models_dir):                           # cfg is set first, then each model, like the real loader
            real_load(models_dir)
            models, engine.models = dict(engine.models), {}
            time.sleep(0.3)
            engine.models.update(models)

        errors = []

        def use():
            try:
                engine.ensure_models()
                engine.models["A_gap"]
            except Exception as exc:                         # noqa: BLE001 - any failure is the bug
                errors.append(repr(exc))
        with patch.object(engine, "load_models", side_effect=slow_load):
            first = threading.Thread(target=use)
            first.start()
            deadline = time.time() + 30
            while not engine.cfg and time.time() < deadline:  # wait until cfg is set but the models are not
                time.sleep(0.005)
            others = [threading.Thread(target=use) for _ in range(3)]
            for t in others:
                t.start()
            for t in [first, *others]:
                t.join()
        self.assertEqual(errors, [])


class CurriculumAndRules(unittest.TestCase):
    def test_bank_is_valid(self):
        self.assertEqual(set(BANK), {"SK001", "SK002", "SK008", "SK009", "SK010", "SK014", "SK017", "SK004", "SK003",
                                     "SK015", "SK026", "SK027", "SK021", "SK028", "SK030", "SK018", "SK032", "SK047",
                                     "SK005", "SK031", "SK022", "SK033"})
        for skill_id, topics in BANK.items():
            curriculum.validate_skill(skill_id, topics)

    def test_broken_topic_is_rejected(self):
        bad = dict(topic(PF, "pf-b1"), quiz=[dict(topic(PF, "pf-b1")["quiz"][0], answer=99)] * 3)
        with self.assertRaises(curriculum.CurriculumError):
            curriculum.validate_topic(bad)

    def test_curated_videos_pass_validation(self):
        bank = curriculum.load()                             # the bank still loads with the videos merged in
        for skill_id, topics in bank.items():
            for t in topics:
                if "video" in t:
                    curriculum.validate_enrichment(t, f"{skill_id}/{t['id']}")
                    self.assertRegex(t["video"]["checked_on"], r"^\d{4}-\d{2}-\d{2}$")

    def test_malformed_video_is_rejected(self):
        good = dict(youtube_id="abcDEF12_-x", title="A title", channel="A channel", why="What it covers.")
        curriculum.validate_enrichment(dict(video=good), "t")
        for bad_id in ("short", "abcDEF12_-x1", "abcDEF12_-\n", "abc DEF12_x", "abcDEF12/-x", None, 12345678901):
            with self.assertRaises(curriculum.CurriculumError):
                curriculum.validate_enrichment(dict(video=dict(good, youtube_id=bad_id)), "t")
        for key in ("title", "channel", "why"):
            with self.assertRaises(curriculum.CurriculumError):
                curriculum.validate_enrichment(dict(video=dict(good, **{key: "  "})), "t")
        with self.assertRaises(curriculum.CurriculumError):
            curriculum.validate_enrichment(dict(video="abcDEF12_-x"), "t")

    # AI-generated lessons must not show a video link the lesson author never checked
    def test_ai_generated_topic_never_shows_a_video(self):
        video = dict(youtube_id="abcDEF12_-x", title="A title", channel="A channel", why="What it covers.")
        lesson = tutor.compose_lesson(dict(topic(PF, "pf-b1"), video=video, ai_generated=True), "standard", "software")
        self.assertNotIn("video", [s["kind"] for s in lesson["sections"]])

    # ---------------------------------------------------------------- lesson versions (honest labels, nothing deleted)
    # Every section of the standard lesson is also in the foundation and challenge versions (open or folded), for all topics
    def test_no_version_deletes_a_section(self):
        missed = {"missed": {"loops": 1}}
        for skill_id, topics in BANK.items():
            for t in topics:
                for prev in ({}, missed):
                    standard = [s["kind"] for s in tutor.compose_lesson(t, "standard", "software", prev)["sections"]]
                    for mode in ("foundation", "challenge", "focused"):
                        kinds = [s["kind"] for s in tutor.compose_lesson(t, mode, "software", prev)["sections"]]
                        self.assertEqual(set(standard) - set(kinds), set(), (t["id"], mode))
                        self.assertEqual(len(kinds), len(set(kinds)), (t["id"], mode))     # nothing doubled either

    # Each MODE_LABELS claim is what compose_lesson really does
    def test_mode_labels_describe_what_each_version_changes(self):
        t = topic(PY, "py-b2")                         # has a visual; exercises authored predict, fill, find_bug
        missed = {"missed": {"loops": 1}}
        kinds = lambda lesson: [s["kind"] for s in lesson["sections"]]
        part = lambda lesson, kind: next(s for s in lesson["sections"] if s["kind"] == kind)
        f = tutor.compose_lesson(t, "foundation", "software", missed)
        self.assertEqual(kinds(f)[:2], ["objective", "focus"])                             # missed ideas first
        first_practice = min(kinds(f).index(k) for k in tutor.PRACTICE_KINDS)
        self.assertEqual(kinds(f).index("mistakes"), first_practice - 1)                   # mistakes just before practice
        types = [e["type"] for e in part(f, "exercises")["exercises"]]
        self.assertEqual(types, ["predict_output", "find_bug", "fill_blank"])               # choosing -> writing
        self.assertNotEqual(types, [e["type"] for e in t["exercises"]])                     # really reordered here
        s = tutor.compose_lesson(t, "standard", "software", missed)
        self.assertNotIn("focus", kinds(s))
        self.assertEqual([e["id"] for e in part(s, "exercises")["exercises"]], [e["id"] for e in t["exercises"]])
        self.assertEqual(kinds(tutor.compose_lesson(t, "focused", "software", missed))[:2], ["objective", "focus"])
        c = tutor.compose_lesson(t, "challenge", "software", {})
        for kind in ("from_zero", "visual", "mistakes"):                                    # folded, not deleted
            self.assertTrue(part(c, kind)["collapsed"], kind)
        self.assertIn("challenge", kinds(c))
        self.assertFalse(part(tutor.compose_lesson(t, "challenge", "software", missed), "mistakes")["collapsed"])
        self.assertIn("folded", tutor.MODE_LABELS["challenge"])
        self.assertNotIn("left out", tutor.MODE_LABELS["challenge"])
        for kind in ("visual", "mistakes"):
            self.assertFalse(part(s, kind)["collapsed"], kind)

    # No decision message promises something the lesson does not do
    def test_decision_messages_make_no_false_promises(self):
        cfg, t, topics = tutor.rules(), topic(PF, "pf-b2"), BANK[PF]
        graded = lambda score, missed: dict(score=score, correct=round(score * 3), total=3, missed_concepts=missed)
        cases = [({}, graded(0.0, ["functions"])),                                         # reteach
                 ({"low_attempts": 1, "missed": {"functions": 1}}, graded(0.0, ["functions"])),   # prerequisite + repeated
                 ({"missed": {"functions": 1}}, graded(2 / 3, ["functions"]))]              # repeated -> foundation
        for prev, g in cases:
            fields, decision = tutor.decide_after_quiz(t, topics, g, prev, cfg)
            for phrase in ("another worked example", "simpler explanation", "different way", "explains it more simply"):
                self.assertNotIn(phrase, decision["message"], decision["case"])
            self.assertEqual(fields["next_mode"], decision["next_mode"])                   # the decision is stored as made
        self.assertEqual([tutor.decide_after_quiz(t, topics, g, p, cfg)[1]["case"] for p, g in cases],
                         ["reteach", "prerequisite", "targeted_practice"])

    # ---------------------------------------------------------------- interactive exercises
    def all_exercises(self):
        return [(t, e) for topics in BANK.values() for t in topics for e in t["exercises"]]

    def test_every_topic_has_three_valid_exercises(self):
        topics = [t for ts in BANK.values() for t in ts]
        self.assertEqual(len(topics), 120)
        for t in topics:
            self.assertEqual(len(t["exercises"]), 3, t["id"])
            self.assertGreaterEqual(len({e["type"] for e in t["exercises"]}), 2, t["id"])
            curriculum.validate_exercises(t["exercises"], f"x/{t['id']}")
        for skill_id, topics in BANK.items():                  # every skill practises all four types
            self.assertEqual({e["type"] for t in topics for e in t["exercises"]}, set(curriculum.EXERCISE_TYPES), skill_id)
        ids = [e["id"] for _, e in self.all_exercises()]
        self.assertEqual(len(ids), 360)
        self.assertEqual(len(set(ids)), 360)
        for t, e in self.all_exercises():                       # code exercises use the topic's language
            if e["language"] in curriculum.RUNNABLE_LANGUAGES:
                self.assertEqual(e["language"], t["example"]["language"], e["id"])

    def test_malformed_exercises_are_rejected(self):
        good = {e["id"]: e for _, e in self.all_exercises()}
        where = lambda e: f"x/{e['id'].rsplit('-e', 1)[0]}"
        broken = [
            dict(good["pf-b1-e1"], type="quiz"), dict(good["pf-b1-e1"], language="cobol"), dict(good["pf-b1-e1"], hint=" "),
            {k: v for k, v in good["pf-b1-e1"].items() if k != "explanation"},
            dict(good["pf-b1-e1"], answer=4), dict(good["pf-b1-e1"], answer=True), dict(good["pf-b1-e1"], options=["1", "1", "2"]),
            dict(good["pf-b1-e1"], options=["1", "2"]), {k: v for k, v in good["pf-b1-e1"].items() if k != "code"},
            dict(good["pf-b1-e2"], code="for n in range(7): print(n)"), dict(good["pf-b1-e2"], code="____ = ____"),
            dict(good["pf-b1-e2"], answers=[]), dict(good["pf-b1-e2"], answers=["x" * 81]),
            {k: v for k, v in good["pf-b1-e2"].items() if k != "expected_output"},
            dict(good["pf-b1-e3"], answer=9), {k: v for k, v in good["pf-b1-e3"].items() if k != "fix"},
            dict(good["pf-b1-e3"], fix=good["pf-b1-e3"]["lines"][3]),
            dict(good["oop-a1-e2"], answer=1),                   # "    def move(self):" appears twice: ambiguous
            dict(good["pf-b2-e3"], lines=["a", "a", "b"]), dict(good["pf-b2-e3"], lines=["a", "b"]),
            {k: v for k, v in good["sql-b1-e1"].items() if k != "setup"}, dict(good["sql-b1-e2"], ignore_case="yes"),
            "not an exercise",
        ]
        for bad in broken:
            with self.assertRaises(curriculum.CurriculumError, msg=str(bad)[:80]):
                curriculum.validate_exercise(bad, where(good["pf-b1-e1"]) if isinstance(bad, str) else where(bad))
        three = topic(PF, "pf-b1")["exercises"]
        for exercises in ([three[0]], three + [dict(three[0], id="pf-b1-e4")], [three[0], three[0]],
                          [dict(e, id=e["id"].replace("pf-b1", "pf-b2")) for e in three], "pf-b1-e1"):
            with self.assertRaises(curriculum.CurriculumError):
                curriculum.validate_exercises(exercises, "SK001/pf-b1")
        with self.assertRaises(curriculum.CurriculumError):    # and through the topic validator used by load()
            curriculum.validate_topic(dict(topic(PF, "pf-b1"), exercises=[dict(three[0], answer=7)] + three[1:]), PF)

    # Every python, sql, javascript (node), java, shell, jsx and typescript answer is checked by running the code
    # (exercise_runner); bash/text/html/css by structure only. JavaScript/Java/JSX/TypeScript checks are skipped, and say
    # so, when node/java (or the frontend's react, react-dom and esbuild) are not installed. TypeScript runs with its
    # types removed by esbuild: what the program does is checked, the types are not.
    def test_exercise_answers_are_checked_by_running_the_code(self):
        from .exercise_runner import is_runnable, missing_tool, verify
        runnable = [e for _, e in self.all_exercises() if is_runnable(e)]
        self.assertEqual(len(runnable), 170)       # + 14 Linux shell (batch 2); + 34 (batch 4); + 21 (batch 5: 14 TypeScript, 7 plain Java)
        self.assertEqual(len([e for e in runnable if e["language"] in ("javascript", "java")]), 40)   # + 7 Spring Boot (plain Java)
        self.assertEqual(len([e for e in runnable if e["language"] == "jsx"]), 14)
        self.assertEqual(len([e for e in runnable if e["language"] == "typescript"]), 14)
        for e in runnable:
            with self.subTest(exercise=e["id"]):
                tool = missing_tool(e["language"])
                if tool:
                    self.skipTest(f"not verified: {tool} not installed")
                self.assertEqual(verify(e), [])
        structure_only = sorted(e["id"] for _, e in self.all_exercises() if not is_runnable(e))
        from .test_batch2_proofs import CALCULATION, STRUCTURE_ONLY   # batch 2: proven there by calculation, or structure only
        from .test_batch3_proofs import CALCULATION as CALCULATION_3, STRUCTURE_ONLY as STRUCTURE_ONLY_3   # batch 3, likewise
        from .test_batch4_proofs import CALCULATION as CALCULATION_4, STRUCTURE_ONLY as STRUCTURE_ONLY_4   # batch 4, likewise
        from .test_batch5_proofs import CALCULATION as CALCULATION_5, STRUCTURE_ONLY as STRUCTURE_ONLY_5   # batch 5, likewise
        self.assertEqual(structure_only, sorted(["pf-i1-e3"] + sorted(CALCULATION | STRUCTURE_ONLY)
                                                + sorted(CALCULATION_3 | STRUCTURE_ONLY_3)
                                                + sorted(CALCULATION_4 | STRUCTURE_ONLY_4)
                                                + sorted(CALCULATION_5 | STRUCTURE_ONLY_5)
                                                + [f"git-{t}-e{i}" for t in ("b1", "b2", "i1", "a1") for i in (1, 2, 3)]
                                                + [f"html-{t}-e{i}" for t in ("b1", "b2", "i1", "i2", "a1") for i in (1, 2, 3)]))

    # The runner really catches wrong answers (so a passing run means something)
    def test_exercise_runner_detects_wrong_answers(self):
        from .exercise_runner import verify
        good = {e["id"]: e for _, e in self.all_exercises()}
        for bad in (dict(good["pf-b1-e1"], answer=0), dict(good["sql-b1-e1"], answer=1),
                    dict(good["pf-b1-e2"], answers=["n % 2 == 1"]), dict(good["sql-b2-e2"], answers=["WHERE"]),
                    dict(good["py-b2-e3"], fix="for i in range(2, len(prices)):"),
                    dict(good["pf-b2-e3"], lines=["a = 1", "b = 2", "print(a + b)"], expected_output="3"),
                    dict(good["sql-i2-e3"], expected_output="Pen; Lamp; Desk")):
            self.assertNotEqual(verify(bad), [], bad["id"])

    # ... also for JavaScript (node) and Java: a wrong option, blank answer, fix or expected output is reported
    def test_exercise_runner_detects_wrong_javascript_and_java_answers(self):
        from .exercise_runner import missing_tool, verify
        good = {e["id"]: e for _, e in self.all_exercises()}
        cases = {"javascript": (dict(good["js-b1-e1"], answer=1), dict(good["js-b2-e2"], answers=["sum - line.price"]),
                                dict(good["js-a1-e3"], fix="for (var i = 0; i < 3; i++) {"), dict(good["js-b2-e3"], expected_output="80"),
                                dict(good["js-a1-e2"], answers=["withTax"])),
                 "java": (dict(good["java-b1-e1"], answer=1), dict(good["java-b1-e2"], answers=["(int)"]),
                          dict(good["java-b2-e3"], fix="for (int i = 0; i < prices.length - 1; i++) {"),
                          dict(good["java-a2-e3"], expected_output="40"), dict(good["java-i1-e2"], answers=["extends"]))}
        for language, bad_cases in cases.items():
            with self.subTest(language=language):
                tool = missing_tool(language)
                if tool:
                    self.skipTest(f"not verified: {tool} not installed")
                for bad in bad_cases:
                    self.assertNotEqual(verify(bad), [], bad["id"])

    # The three batch-1 skills meet the same standard as the first six: stages up to Advanced, every lecture part, a
    # checked video and three exercises per topic; CSS exercises show the HTML they style
    def test_batch_one_skills_meet_the_curated_standard(self):
        for skill_id, prefix, count in (("SK017", "html", 5), ("SK004", "js", 5), ("SK003", "java", 6)):
            topics = BANK[skill_id]
            self.assertEqual(len(topics), count, skill_id)
            self.assertEqual([t["stage"] for t in topics][0], "Beginner")
            self.assertEqual({t["stage"] for t in topics}, set(tutor.STAGES), skill_id)
            self.assertEqual(len(tutor.topics_in_scope(topics, "Advanced")), count)
            for t in topics:
                self.assertTrue(t["id"].startswith(f"{prefix}-"), t["id"])
                for key in curriculum.ENRICHMENT_KEYS:
                    self.assertIn(key, t, (t["id"], key))
                self.assertEqual(len(t["recall"]), 2, t["id"])
                self.assertRegex(t["video"]["checked_on"], r"^\d{4}-\d{2}-\d{2}$")
                self.assertIsInstance(t["video"]["minutes"], int)
                self.assertEqual(len(t["exercises"]), 3, t["id"])
                for e in t["exercises"]:
                    if e["language"] == "css":
                        self.assertTrue(e.get("setup", "").lstrip().startswith("<"), e["id"])

    # Batch 2 (Linux, Networking, Cloud) meets the same standard; its videos are marked "author must watch" (no length
    # until the author has watched them), and Linux exercises are run in GNU bash (shell) or proven by calculation
    def test_batch_two_skills_meet_the_curated_standard(self):
        for skill_id, prefix, count in (("SK015", "linux", 6), ("SK026", "net", 6), ("SK027", "cloud", 5)):
            topics = BANK[skill_id]
            self.assertEqual(len(topics), count, skill_id)
            self.assertEqual({t["stage"] for t in topics}, set(tutor.STAGES), skill_id)
            for t in topics:
                self.assertTrue(t["id"].startswith(f"{prefix}-"), t["id"])
                for key in curriculum.ENRICHMENT_KEYS:
                    self.assertIn(key, t, (t["id"], key))
                self.assertEqual(len(t["recall"]), 2, t["id"])
                self.assertIs(t["video"]["author_must_watch"], True, t["id"])
                self.assertEqual((len(t["quiz"]), len(t["diagnostic"]), len(t["exercises"])), (3, 2, 3), t["id"])
                for r in t["requires"]:                           # prerequisites stay inside the skill
                    self.assertTrue(r.startswith(f"{prefix}-"), (t["id"], r))
        self.assertIn("net-b2", topic("SK027", "cloud-i1")["explanation"])   # the CIDR minimum is repeated, naming net-b2

    # Batch 3 (Docker, REST API Design, AWS) meets the same standard; its videos are marked "author must watch", no
    # exercise is run (Docker is never started; REST and AWS answers are proven in test_batch3_proofs), and the skills
    # that build on other skills repeat the minimum they need, naming the topic it comes from
    def test_batch_three_skills_meet_the_curated_standard(self):
        for skill_id, prefix, count in (("SK030", "docker", 6), ("SK021", "rest", 6), ("SK028", "aws", 6)):
            topics = BANK[skill_id]
            self.assertEqual(len(topics), count, skill_id)
            self.assertEqual({t["stage"] for t in topics}, set(tutor.STAGES), skill_id)
            for t in topics:
                self.assertTrue(t["id"].startswith(f"{prefix}-"), t["id"])
                for key in curriculum.ENRICHMENT_KEYS:
                    self.assertIn(key, t, (t["id"], key))
                self.assertEqual(len(t["recall"]), 2, t["id"])
                self.assertIs(t["video"]["author_must_watch"], True, t["id"])
                self.assertEqual((len(t["quiz"]), len(t["diagnostic"]), len(t["exercises"])), (3, 2, 3), t["id"])
                for r in t["requires"]:                           # prerequisites stay inside the skill
                    self.assertTrue(r.startswith(f"{prefix}-"), (t["id"], r))
                for e in t["exercises"]:
                    self.assertNotIn(e["language"], curriculum.RUNNABLE_LANGUAGES, e["id"])
        self.assertIn("cloud-i2", topic("SK028", "aws-b2")["explanation"])   # the deny-wins rule is repeated
        self.assertIn("cloud-i1", topic("SK028", "aws-i1")["explanation"])   # and the CIDR minimum

    # Batch 4 (React, CI/CD, ETL and Data Pipelines) meets the same standard; its videos are marked "author must watch".
    # React's jsx, cicd-b2's shell and ETL's python and sql exercises are run; the other answers are proven in
    # test_batch4_proofs. Skills that build on other skills repeat the minimum they need, naming the topic it comes from.
    def test_batch_four_skills_meet_the_curated_standard(self):
        for skill_id, prefix, count in (("SK018", "react", 6), ("SK032", "cicd", 6), ("SK047", "etl", 6)):
            topics = BANK[skill_id]
            self.assertEqual(len(topics), count, skill_id)
            self.assertEqual({t["stage"] for t in topics}, set(tutor.STAGES), skill_id)
            for t in topics:
                self.assertTrue(t["id"].startswith(f"{prefix}-"), t["id"])
                for key in curriculum.ENRICHMENT_KEYS:
                    self.assertIn(key, t, (t["id"], key))
                self.assertEqual(len(t["recall"]), 2, t["id"])
                self.assertIs(t["video"]["author_must_watch"], True, t["id"])
                self.assertEqual((len(t["quiz"]), len(t["diagnostic"]), len(t["exercises"])), (3, 2, 3), t["id"])
                for r in t["requires"]:                           # prerequisites stay inside the skill
                    self.assertTrue(r.startswith(f"{prefix}-"), (t["id"], r))
        for skill_id, tid, named in (("SK018", "react-b1", "js-b2"), ("SK018", "react-b1", "html-b1"),
                                     ("SK018", "react-i1", "js-i1"), ("SK018", "react-i2", "js-b2"),
                                     ("SK018", "react-i3", "js-i2"), ("SK032", "cicd-b1", "git-b2"),
                                     ("SK032", "cicd-b2", "linux-a1"), ("SK032", "cicd-i3", "docker-i1"),
                                     ("SK032", "cicd-i3", "docker-b1"), ("SK047", "etl-b1", "py-b2"),
                                     ("SK047", "etl-b2", "py-i2"), ("SK047", "etl-i2", "sql-b1"),
                                     ("SK047", "etl-i2", "sql-i2"), ("SK047", "etl-a2", "py-a1")):
            self.assertIn(named, topic(skill_id, tid)["explanation"], (tid, named))   # the repeated minimum is named

    # Batch 5 (TypeScript, Kubernetes, Spring Boot, Terraform) meets the same standard; its videos are marked "author must
    # watch". TypeScript's typescript exercises are run with the types removed (not checked); Spring Boot's java exercises
    # are run as PLAIN JAVA (Spring itself is never run); Kubernetes (no cluster) and Terraform (no terraform binary) are
    # never run: their answers are proven by calculation in test_batch5_proofs. Skills that build on other skills repeat
    # the minimum they need, naming the topic it comes from.
    def test_batch_five_skills_meet_the_curated_standard(self):
        for skill_id, prefix, count in (("SK005", "ts", 6), ("SK031", "k8s", 6), ("SK022", "spring", 6),
                                        ("SK033", "tf", 6)):
            topics = BANK[skill_id]
            self.assertEqual(len(topics), count, skill_id)
            self.assertEqual({t["stage"] for t in topics}, set(tutor.STAGES), skill_id)
            for t in topics:
                self.assertTrue(t["id"].startswith(f"{prefix}-"), t["id"])
                for key in curriculum.ENRICHMENT_KEYS:
                    self.assertIn(key, t, (t["id"], key))
                self.assertEqual(len(t["recall"]), 2, t["id"])
                self.assertIs(t["video"]["author_must_watch"], True, t["id"])
                self.assertEqual((len(t["quiz"]), len(t["diagnostic"]), len(t["exercises"])), (3, 2, 3), t["id"])
                for r in t["requires"]:                           # prerequisites stay inside the skill
                    self.assertTrue(r.startswith(f"{prefix}-"), (t["id"], r))
        for t in BANK["SK031"] + BANK["SK033"]:                   # Kubernetes and Terraform are never run
            for e in t["exercises"]:
                self.assertNotIn(e["language"], curriculum.RUNNABLE_LANGUAGES, e["id"])
        for t in BANK["SK022"]:                                   # Spring Boot runs plain Java only, never Spring
            for e in t["exercises"]:
                self.assertIn(e["language"], ("java", "text"), e["id"])
                if e["language"] == "java":
                    self.assertNotIn("springframework", json.dumps(e), e["id"])
        for skill_id, tid, named in (("SK005", "ts-b1", "js-b1"), ("SK005", "ts-b2", "js-b2"), ("SK005", "ts-i3", "js-i2"),
                                     ("SK005", "ts-a1", "js-a1"), ("SK031", "k8s-b1", "docker-b1"),
                                     ("SK031", "k8s-b2", "docker-b2"), ("SK031", "k8s-i2", "docker-i2"),
                                     ("SK031", "k8s-i3", "docker-i2"), ("SK022", "spring-b1", "java-i1"),
                                     ("SK022", "spring-b2", "java-i1"), ("SK022", "spring-b2", "oop-a1"),
                                     ("SK022", "spring-i1", "rest-b2"), ("SK022", "spring-i1", "rest-i1"),
                                     ("SK022", "spring-i3", "java-i2"), ("SK022", "spring-a1", "java-a1"),
                                     ("SK022", "spring-a1", "rest-i1"), ("SK033", "tf-b1", "aws-a1"),
                                     ("SK033", "tf-b2", "aws-i1"), ("SK033", "tf-b2", "aws-i2"),
                                     ("SK033", "tf-a1", "aws-b2")):
            self.assertIn(named, topic(skill_id, tid)["explanation"], (tid, named))   # the repeated minimum is named

    # The TypeScript runner really catches wrong answers (so a passing run means something); every batch-5 exercise's
    # wrong answer is also checked in test_batch5_proofs.WrongAnswersAreCaught
    def test_exercise_runner_detects_wrong_typescript_answers(self):
        from .exercise_runner import missing_tool, verify
        if missing_tool("typescript"):
            self.skipTest(f"not verified: {missing_tool('typescript')} not installed")
        good = {e["id"]: e for _, e in self.all_exercises()}
        for bad in (dict(good["ts-b1-e1"], answer=2), dict(good["ts-b1-e3"], answers=["size"]),
                    dict(good["ts-i1-e3"], fix=good["ts-i1-e3"]["lines"][5]), dict(good["ts-i2-e2"], answers=["name"]),
                    dict(good["ts-i3-e3"], expected_output="NaN"), dict(good["ts-a1-e1"], answer=1)):
            self.assertNotEqual(verify(bad), [], bad["id"])

    # ... and the Java runner catches wrong Spring Boot (plain Java) answers
    def test_exercise_runner_detects_wrong_spring_boot_answers(self):
        from .exercise_runner import missing_tool, verify
        if missing_tool("java"):
            self.skipTest(f"not verified: {missing_tool('java')} not installed")
        good = {e["id"]: e for _, e in self.all_exercises()}
        for bad in (dict(good["spring-b2-e1"], answer=1), dict(good["spring-b2-e2"], answers=["notifier"]),
                    dict(good["spring-i1-e2"], fix=good["spring-i1-e2"]["lines"][7]),
                    dict(good["spring-i2-e2"], answers=["get"]), dict(good["spring-i3-e3"], answer=1),
                    dict(good["spring-a1-e2"], expected_output="404 404 500")):
            self.assertNotEqual(verify(bad), [], bad["id"])

    # The JSX runner really catches wrong React answers (so a passing run means something)
    def test_exercise_runner_detects_wrong_jsx_answers(self):
        from .exercise_runner import missing_tool, verify
        if missing_tool("jsx"):
            self.skipTest(f"not verified: {missing_tool('jsx')} not installed")
        good = {e["id"]: e for _, e in self.all_exercises()}
        for bad in (dict(good["react-b1-e1"], answer=3), dict(good["react-b1-e2"], answers=["badge"]),
                    dict(good["react-b2-e3"], fix=good["react-b2-e3"]["lines"][4].replace("shipping={300}", "shipping=\"300\"")),
                    dict(good["react-i2-e1"], answer=1), dict(good["react-i2-e2"], answers=["filter"]),
                    dict(good["react-a1-e2"], answers=["createContext"])):
            self.assertNotEqual(verify(bad), [], bad["id"])

    # The shell runner really catches wrong Linux answers too
    def test_exercise_runner_detects_wrong_shell_answers(self):
        from .exercise_runner import missing_tool, verify
        if missing_tool("shell"):
            self.skipTest("not verified: GNU bash not installed")
        good = {e["id"]: e for _, e in self.all_exercises()}
        for bad in (dict(good["linux-b1-e1"], answer=1), dict(good["linux-b2-e2"], answers=["3"]),
                    dict(good["linux-b2-e3"], fix='grep "Error" report.txt'), dict(good["linux-i1-e3"], expected_output="5"),
                    dict(good["linux-a1-e2"], answers=["||"]), dict(good["linux-a2-e3"], fix='export PATH="$PWD/tools:"')):
            self.assertNotEqual(verify(bad), [], bad["id"])

    # Every short answer in the bank is accepted in its sample form and rejected for "no idea" (what answers() sends as wrong)
    def test_every_short_answer_accepts_its_sample(self):
        shorts = [q for ts in BANK.values() for t in ts for q in t["quiz"] + t["diagnostic"] if q["type"] == "short"]
        self.assertTrue(shorts)
        for q in shorts:
            self.assertTrue(tutor.grade_question(q, q["sample_answer"])[0], q["id"])
            self.assertFalse(tutor.grade_question(q, "no idea")[0], q["id"])

    def test_exercise_grading_and_normalisation(self):
        for _, e in self.all_exercises():
            right = (e["answers"][0] if e["type"] == "fill_blank" else list(e["lines"]) if e["type"] == "order_steps"
                     else e["answer"])
            wrong = ("no idea" if e["type"] == "fill_blank" else tutor.shuffled_lines(e) if e["type"] == "order_steps"
                     else (e["answer"] + 1) % len(e.get("options") or e["lines"]))
            self.assertTrue(tutor.check_exercise(e, right)["correct"], e["id"])
            self.assertFalse(tutor.check_exercise(e, wrong)["correct"], e["id"])
            self.assertTrue(tutor.exercise_answer_ok(e, right) and tutor.exercise_answer_ok(e, wrong), e["id"])
        ex = {e["id"]: e for _, e in self.all_exercises()}
        for eid, given, ok in (("pf-b1-e2", "n%2==0", True), ("pf-b1-e2", "  n % 2  ==  0 ", True), ("pf-b1-e2", "n % 2 == 1", False),
                               ("py-i1-e2", 'greeting="Hi"', True), ("py-i1-e2", "greeting = 'Hi'", True),
                               ("py-b1-e3", "Int(year)", False), ("sql-b1-e2", "is null;", True), ("sql-i1-e2", "left outer", True),
                               ("dsa-i1-e2", "target-n", True), ("dsa-i1-e2", "n - target", False), ("pf-b1-e1", "1", True)):
            self.assertEqual(tutor.check_exercise(ex[eid], given)["correct"], ok, (eid, given))
        self.assertFalse(tutor.exercise_answer_ok(ex["pf-b2-e3"], ["only one line"]))
        self.assertFalse(tutor.exercise_answer_ok(ex["pf-b1-e1"], True))
        shown = tutor.check_exercise(ex["pf-b1-e3"], None, reveal=True)
        self.assertEqual(shown["correct_answer"], "Line 4: if m > 50:")
        self.assertEqual(shown["fixed_line"], "if m >= 50:")

    def test_short_answer_grading_uses_keywords(self):
        q = next(q for t in BANK.values() for tp in t for q in tp["quiz"] if q["type"] == "short")
        self.assertTrue(tutor.grade_question(q, q["sample_answer"])[0])
        self.assertFalse(tutor.grade_question(q, "")[0])

    def test_rules_override_and_bad_json(self):
        with patch.dict(os.environ, {"C4_TUTOR_RULES": '{"mastery_threshold": 0.9, "unknown": 1}'}):
            self.assertEqual(tutor.rules()["mastery_threshold"], 0.9)
            self.assertNotIn("unknown", tutor.rules())
        with patch.dict(os.environ, {"C4_TUTOR_RULES": "not json"}):
            self.assertEqual(tutor.rules(), tutor.DEFAULT_RULES)


class DeliveryPolicy(unittest.TestCase):
    """System-decided lesson delivery (delivery.py): pure rules, no database."""
    METHODS = ("online_courses", "video_tutorials", "reading", "hands_on_projects", "interactive_exercises",
               "instructor_led", "group_learning", "other")
    PROFILES = (dict(level="Novice", entry_stage="Beginner"), dict(level="Developing", entry_stage="Beginner"),
                dict(level="Developing", entry_stage="Intermediate"), dict(level="Experienced", entry_stage="Intermediate"),
                dict(level="Experienced", entry_stage="Beginner"))

    def test_every_curated_topic_has_an_author_assigned_type(self):
        topics = [t for ts in BANK.values() for t in ts]
        counts = {k: sum(t["delivery_type"] == k for t in topics) for k in delivery.DELIVERY_TYPES}
        self.assertEqual(counts, dict(syntax=56, procedure=19, layout=3, concept=42))
        self.assertEqual(topic(PF, "pf-i1")["delivery_type"], "procedure")
        self.assertEqual({t["delivery_type"] for t in BANK[GIT]}, {"procedure"})
        with self.assertRaises(curriculum.CurriculumError):
            curriculum.validate_topic(dict(topic(PF, "pf-b1"), delivery_type="commands"), PF)
        # AI-generated topics have no delivery_type: the worked example's language is the fallback
        for language, expected in (("bash", "procedure"), ("css", "layout"), ("java", "syntax"), ("text", "concept")):
            ai = {k: v for k, v in topic(PF, "pf-b1").items() if k != "delivery_type"}
            self.assertEqual(delivery.delivery_type(dict(ai, example=dict(ai["example"], language=language))), expected)

    def scenarios(self, t):
        """Every student state the policy distinguishes, for one topic."""
        avail_sets = [delivery.FORMATS, tuple(f for f in delivery.FORMATS if f != "reading")]
        states = [{}, dict(state="needs_revision", next_mode="focused", source="quiz", last_score=0.6)]
        states += [dict(state="needs_revision", next_mode="foundation", source="quiz", last_score=0.0, avoid_lead=f)
                   for f in delivery.FORMATS]
        return [(a, s, p) for a in avail_sets for s in states for p in self.PROFILES]

    # For every topic, every preference combination and every student state: no format is missing or doubled, the
    # preference adds at most 1, a re-teach never starts with the failed lead, and the preference never changes the
    # lead to a format whose topic fit is 2 or more below the system's choice
    def test_policy_over_all_topics_and_every_preference_combination(self):
        combos = [[m for i, m in enumerate(self.METHODS) if mask >> i & 1] for mask in range(2 ** len(self.METHODS))]
        checked = 0
        for t in [t for ts in BANK.values() for t in ts]:
            fit = delivery.TOPIC_FIT[t["delivery_type"]]
            for avail, progress, profile in self.scenarios(t):
                baseline = delivery.choose_delivery(t, progress, profile, [], available=avail)
                for prefs in combos:
                    d = delivery.choose_delivery(t, progress, profile, prefs, available=avail)
                    self.assertEqual(sorted(d["order"]), sorted(avail), (t["id"], prefs))           # nothing hidden
                    self.assertEqual(d["lead"], d["order"][0])
                    self.assertEqual(d["lead_without_preference"], baseline["lead"])
                    for f, part in d["scores"].items():
                        self.assertIn(part["preference"], (0, 1))
                        self.assertEqual(part["total"], part["topic"] + part["results"] + part["level"] + part["preference"])
                    if progress.get("avoid_lead") in avail:
                        self.assertNotEqual(d["lead"], progress["avoid_lead"], (t["id"], progress))
                    if d["lead"] != baseline["lead"]:
                        self.assertLessEqual(fit[baseline["lead"]] - fit[d["lead"]], 1, (t["id"], prefs, progress))
                    if fit[baseline["lead"]] - fit[d["lead"]] >= 2:
                        self.fail(f"preference beat the topic: {t['id']} {prefs} {progress}")
                    checked += 1
        self.assertEqual(checked, 120 * 2 * (2 + len(delivery.FORMATS)) * 5 * 256)

    # The guard is what keeps the rule above true when a quiz result closes the topic gap
    def test_preference_guard(self):
        t = topic("SK017", "html-i2")                                          # layout: video 3, interactive 1
        focused = dict(state="needs_revision", next_mode="focused", source="quiz", last_score=0.6)
        profile = dict(level="Developing", entry_stage="Intermediate")
        d = delivery.choose_delivery(t, focused, profile, ["interactive_exercises"])
        self.assertEqual(d["scores"]["interactive"]["total"], 4)              # 1 + 2 (focused) + 1 (preference)
        self.assertEqual(d["lead"], "video")                                  # but the topic fit gap is 2: guarded
        self.assertTrue(d["guard_applied"])
        self.assertIn("Preference: your preference for interactive coding exercises was considered, but this topic fits "
                      "the video much better, so the lesson still starts with it.", d["reasons"])

    # Results and level change the lead as the rule says
    def test_results_and_level_signals(self):
        t = topic(PF, "pf-b1")                                                 # syntax
        dev = dict(level="Developing", entry_stage="Intermediate")
        self.assertEqual(delivery.choose_delivery(t, {}, dev, [])["lead"], "interactive")
        self.assertEqual(delivery.choose_delivery(t, {}, dict(level="Novice", entry_stage="Beginner"), [])["lead"], "worked_example")
        focused = delivery.choose_delivery(t, dict(state="needs_revision", next_mode="focused"), dev, [])
        self.assertEqual(focused["scores"]["interactive"]["results"], 2)
        self.assertIn("Results: your last quiz showed some gaps, so the interactive exercises get extra weight to practise them.",
                      focused["reasons"])
        reteach = delivery.choose_delivery(t, dict(state="needs_revision", next_mode="foundation", avoid_lead="interactive",
                                                   source="quiz", last_score=0.2), dev, [])
        self.assertEqual(reteach["lead"], "worked_example")
        exp = delivery.choose_delivery(topic(GIT, "git-b1"), {}, dict(level="Experienced", entry_stage="Intermediate"), [])
        self.assertEqual(exp["scores"]["hands_on"]["level"], 1)
        self.assertEqual(exp["lead"], "worked_example")                       # procedure: worked 3 ties hands-on 2+1
        mastered = delivery.choose_delivery(t, dict(state="mastered", next_mode="foundation", avoid_lead="interactive"), dev, [])
        self.assertIsNone(mastered["decision"])                               # only a pending decision counts

    # The reason lines name the deciding factors in this order: topic, results, level, preference
    def test_reason_order(self):
        order = ("Topic:", "Results:", "Level:", "Preference:")
        for t in [t for ts in BANK.values() for t in ts]:
            for _, progress, profile in self.scenarios(t):
                d = delivery.choose_delivery(t, progress, profile, ["video_tutorials", "online_courses"])
                tags = [next(i for i, p in enumerate(order) if r.startswith(p)) for r in d["reasons"]]
                self.assertEqual(tags, sorted(tags), (t["id"], d["reasons"]))
                self.assertEqual(tags[0], 0)
        d = delivery.choose_delivery(topic(PF, "pf-b1"), {}, {}, ["online_courses"],
                                     available=delivery.available_formats(topic(PF, "pf-b1")))   # no course here
        self.assertIn("Preference: your preference for online courses was considered. No course at this level in the "
                      "dataset.", d["reasons"])

    # The three example students of the design, on the same topic (html-i2, layout), with the exact reason text
    def test_three_example_students(self):
        t = topic("SK017", "html-i2")
        available = delivery.available_formats(t)                             # curated video; no extra reading
        s1 = delivery.choose_delivery(t, dict(state="needs_revision", next_mode="foundation", avoid_lead="video",
                                              source="quiz", last_score=0.0),
                                      dict(level="Novice", entry_stage="Beginner"), ["video_tutorials"], available)
        s2 = delivery.choose_delivery(t, {}, dict(level="Developing", entry_stage="Intermediate"), [], available)
        s3 = delivery.choose_delivery(t, {}, dict(level="Experienced", entry_stage="Intermediate"), ["hands_on_projects"], available)
        topic_line = "Topic: this topic is about how a page looks (layout), so the video fits it best."
        self.assertEqual((s1["order"], s1["lead_text"]), (["worked_example", "video", "hands_on", "interactive", "guided_walkthrough", "study_with_others"],
                                                          "Starts with: the worked example."))
        self.assertEqual(s1["reasons"], [
            topic_line,
            "Results: your last quiz score was below 50%, so this time the lesson starts with the worked example instead of the video.",
            "Level: you start this skill at Beginner and your learner profile is Novice, so the worked example gets extra weight.",
            "Preference: your preference for video tutorials was also considered."])
        self.assertEqual((s2["order"], s2["lead_text"], s2["reasons"]),
                         (["video", "worked_example", "hands_on", "interactive", "guided_walkthrough", "study_with_others"], "Starts with: the video.",
                          [topic_line]))
        self.assertEqual((s3["order"], s3["lead_text"]), (["hands_on", "video", "worked_example", "interactive", "guided_walkthrough", "study_with_others"],
                                                          "Starts with: the practical task."))
        self.assertEqual(s3["reasons"], [
            topic_line,
            "Level: your learner profile is Experienced, so the practical task gets extra weight.",
            "Preference: your preference for hands-on projects tipped the balance: without it, the lesson would start with the video."])

    # Nothing is hidden in a real lesson: every available format is a section exactly once, after "How it works"
    def test_lessons_contain_every_available_format(self):
        kind_of = dict(video="video", worked_example="worked_example", interactive="exercises", reading="read_more",
                       hands_on="practical", course="course", guided_walkthrough="walkthrough", study_with_others="study")
        extras = dict(reading=dict(title="Docs", type="documentation", level="Beginner", url="https://example.com/d"))
        for t in [t for ts in BANK.values() for t in ts]:
            for profile in self.PROFILES:
                for prefs in ([], ["video_tutorials", "hands_on_projects"], ["interactive_exercises", "reading"]):
                    avail = delivery.available_formats(t, extras)
                    plan = delivery.choose_delivery(t, {}, profile, prefs, available=avail)
                    for mode in tutor.LESSON_MODES:
                        lesson = tutor.compose_lesson(t, mode, "software", {}, plan, extras=extras)
                        kinds = [s["kind"] for s in lesson["sections"]]
                        for f in avail:
                            self.assertEqual(kinds.count(kind_of[f]), 1, (t["id"], f, mode))
                            self.assertGreater(kinds.index(kind_of[f]), kinds.index("explanation"))
                        self.assertEqual(lesson["delivery"]["order"], plan["order"])

    # Extra content: the rule (not the checkbox) decides; a re-teach reads at or below the stage, a concept first visit
    # at the stage or (only if none there) above
    def test_extra_content_rule_and_stage_direction(self):
        rule = delivery.extra_content_rule
        self.assertEqual(rule("syntax", None, True), dict(reading=None, video=None, course="at"))
        self.assertEqual(rule("concept", None, True), dict(reading="up", video=None, course="at"))
        self.assertEqual(rule("syntax", "reteach", True), dict(reading="down", video=None, course="down"))
        self.assertEqual(rule("layout", None, False), dict(reading=None, video="up", course="at"))
        self.assertEqual(rule("syntax", "reteach", False), dict(reading="down", video="down", course="down"))
        self.assertEqual(rule("concept", "focused", True), dict(reading="up", video=None, course="at"))
        eng = service.engine()
        import pandas as pd
        rows = [dict(resource_id=f"R{i}", title=f"{lvl} doc", skill_id="SKX", skill_name="X", resource_type="documentation",
                     level=lvl, duration_hours=1.0, rating=4.0, is_free=1, provider_type="free", url=f"https://example.com/{i}",
                     source="test") for i, lvl in enumerate(("Beginner", "Advanced"))]
        with patch.object(eng, "res", pd.DataFrame(rows)):
            self.assertEqual(eng.level_resource("SKX", "documentation", "Intermediate", "down")[1], "Beginner")
            self.assertEqual(eng.level_resource("SKX", "documentation", "Intermediate", "up")[1], "Advanced")
            self.assertEqual(eng.level_resource("SKX", "documentation", "Beginner", "down")[1], "Beginner")
            self.assertEqual(eng.level_resource("SKX", "documentation", "Advanced", "down")[1], "Advanced")
        with patch.object(eng, "res", pd.DataFrame(rows[1:])):                 # only an Advanced document
            self.assertEqual(eng.level_resource("SKX", "documentation", "Beginner", "down"), (None, None))   # never above


class NewFormats(unittest.TestCase):
    """Commit 3: every learning method appears in lessons (course, guided walkthrough, study with others)."""
    def all_topics(self):
        return [t for ts in BANK.values() for t in ts]

    # Every form method maps to a lesson format, except "other", which is recorded only
    def test_every_method_maps_to_a_format_or_is_recorded_only(self):
        from app.component04_roadmap.analysis import METHOD_RESOURCE_TYPES          # the form's 8 learning methods
        self.assertEqual(set(METHOD_RESOURCE_TYPES), set(delivery.METHOD_FORMAT) | set(delivery.RECORDED_ONLY))
        self.assertEqual(set(delivery.METHOD_FORMAT) & set(delivery.RECORDED_ONLY), set())
        named = list(delivery.METHOD_FORMAT.values())                                # one method per format; the
        self.assertEqual(len(named), len(set(named)))                                  # worked example is always part
        self.assertEqual(set(named), set(delivery.FORMATS) - {"worked_example"})       # of the lesson (no method)
        self.assertEqual(sorted(delivery.TIE_ORDER), sorted(delivery.FORMATS))
        old = [f for f in delivery.TIE_ORDER if f in ("worked_example", "video", "interactive", "reading", "hands_on")]
        self.assertEqual(old, ["worked_example", "video", "interactive", "reading", "hands_on"])     # commit 2 order kept
        for dtype, row in delivery.TOPIC_FIT.items():
            self.assertEqual(set(row), set(delivery.FORMATS), dtype)
            self.assertTrue(all(0 <= v <= 3 for v in row.values()), dtype)
        self.assertEqual({k: (r["course"], r["guided_walkthrough"], r["study_with_others"]) for k, r in delivery.TOPIC_FIT.items()},
                         dict(syntax=(1, 2, 1), procedure=(1, 2, 1), layout=(1, 1, 1), concept=(1, 1, 2)))

    # The system opens its top 3 formats and folds the rest; folded formats are still in the lesson
    def test_top_three_open_and_the_rest_folded(self):
        extras = dict(course=dict(title="A course", type="course", level="Beginner", url="https://example.com/c"))
        for t in self.all_topics():
            for prefs in ([], ["online_courses", "group_learning", "instructor_led"]):
                avail = delivery.available_formats(t, extras)
                plan = delivery.choose_delivery(t, {}, dict(level="Developing", entry_stage="Beginner"), prefs, available=avail)
                lesson = tutor.compose_lesson(t, "standard", "software", {}, plan, extras=extras)
                parts = [s for s in lesson["sections"] if s.get("format")]
                self.assertEqual([s["format"] for s in parts], plan["order"])
                self.assertEqual(sorted(s["format"] for s in parts), sorted(avail))            # nothing removed
                for i, s in enumerate(parts):
                    self.assertEqual(bool(s.get("collapsed")), i >= delivery.OPEN_FORMATS, (t["id"], s["format"]))
                self.assertEqual(lesson["delivery"]["open"], plan["order"][:3])
                folded = plan["order"][3:]
                self.assertEqual(lesson["delivery"]["folded"], folded)
                self.assertIn(f"the other {len(folded)} (", plan["length_note"])
                self.assertIn("folded below. Open them any time.", plan["length_note"])

    # No label claims a real instructor or a real group
    def test_no_label_claims_a_real_instructor_or_group(self):
        claims = ("your instructor", "your teacher", "your tutor", "your group", "we will connect", "matched with",
                  "we connect", "an instructor will", "live class")
        for t in self.all_topics():
            lesson = tutor.compose_lesson(t, "standard", "software", {})
            walk = next(s for s in lesson["sections"] if s["kind"] == "walkthrough")
            study = next(s for s in lesson["sections"] if s["kind"] == "study")
            self.assertTrue(walk["title"].startswith("Guided walkthrough (instructor-style): "), t["id"])
            self.assertIn("No instructor is involved", walk["note"])
            self.assertIn("The system does not connect you with other students", study["note"])
            text = " ".join(str(v) for s in (walk, study) for v in s.values()).lower()
            for claim in claims:
                self.assertNotIn(claim, text, (t["id"], claim))
        reasons = " ".join(delivery.choose_delivery(topic(PF, "pf-b1"), {}, {}, ["instructor_led", "group_learning"])["reasons"])
        for claim in claims:
            self.assertNotIn(claim, reasons.lower())

    # The walkthrough is built only from the worked example's steps; its checks carry no answer to the browser
    def test_walkthrough_is_built_from_the_worked_example(self):
        for t in self.all_topics():
            steps = t["example"]["steps"]
            checks = tutor.walkthrough_checks(t)
            self.assertEqual(len(checks), max(0, len(steps) - 2), t["id"])
            for c in checks:
                k = c["before_step"]
                self.assertEqual(sorted(c["options"]), sorted(steps[k:]))                  # the steps not shown yet
                self.assertEqual(c["options"][c["answer"]], steps[k])
                self.assertEqual(set(tutor.public_walkthrough_check(c)), {"id", "before_step", "prompt", "options"})
                wrong = (c["answer"] + 1) % len(c["options"])
                self.assertNotIn("correct_answer", tutor.check_walkthrough(c, wrong))       # "Not quite" only
                self.assertTrue(tutor.check_walkthrough(c, c["answer"])["correct"])
            walk = next(s for s in tutor.compose_lesson(t, "standard", "software", {})["sections"] if s["kind"] == "walkthrough")
            self.assertEqual((walk["code"], walk["steps"]), (t["example"]["code"], steps))

    def test_study_with_others_is_built_from_the_topic(self):
        for t in self.all_topics():
            study = tutor.study_with_others(t)
            self.assertEqual(len(study["questions"]), 2)
            self.assertIn(t["key_ideas"][-1], study["questions"][0])
            self.assertIn(t["mistakes"][0], study["questions"][1])
            self.assertIn(t["practice"], study["pair_task"])
            for m in t["mistakes"]:
                self.assertIn(m, study["pair_task"])
        py = tutor.study_with_others(topic(PY, "py-b2"))
        self.assertEqual(py["questions"][0], "Explain to each other, in your own words: 'for loops visit each item; while "
                         "loops repeat until a condition is false.' Each of you gives one example from your own code.")

    # "Other": the note is shown as recorded and never parsed, so it cannot change the delivery
    def test_other_note_is_recorded_and_never_changes_the_delivery(self):
        t = topic(PF, "pf-b1")
        profile = dict(level="Developing", entry_stage="Beginner")
        for base in ([], ["video_tutorials"]):
            plain = delivery.choose_delivery(t, {}, profile, base)
            noted = delivery.choose_delivery(t, {}, profile, base + ["other"], note="please start with the video first")
            self.assertEqual((noted["order"], noted["lead"]), (plain["order"], plain["lead"]))
            self.assertEqual(noted["reasons"][:len(plain["reasons"])], plain["reasons"])
            self.assertEqual(noted["reasons"][-1], "Preference: your note 'please start with the video first' was recorded.")

    # Absent course: mentioned only when the student chose online courses (consistent with commit 2)
    def test_absent_course_is_mentioned_only_when_chosen(self):
        t = topic(PF, "pf-b1")
        avail = delivery.available_formats(t)                                          # no course in extras
        chosen = delivery.choose_delivery(t, {}, {}, ["online_courses"], available=avail)
        self.assertIn("Preference: your preference for online courses was considered. No course at this level in the "
                      "dataset.", chosen["reasons"])
        other = delivery.choose_delivery(t, {}, {}, ["video_tutorials"], available=avail)
        self.assertFalse(any("course" in r for r in other["reasons"]))
        self.assertNotIn("course", other["order"])

    # A procedure re-teach can now lead with the walkthrough, and says it is the same worked example step by step
    def test_walkthrough_lead_says_it_is_the_same_worked_example(self):
        t = topic(PF, "pf-i1")                                                         # procedure
        d = delivery.choose_delivery(t, dict(state="needs_revision", next_mode="foundation", avoid_lead="worked_example",
                                             source="quiz", last_score=0.1),
                                     dict(level="Novice", entry_stage="Beginner"), [], available=delivery.available_formats(t))
        self.assertEqual(d["lead"], "guided_walkthrough")
        self.assertEqual(d["lead_text"], "Starts with: the guided walkthrough (the same worked example, taught step by step "
                                         "with checks).")
        self.assertIn("Results: your last quiz score was below 50%, so this time the lesson starts with the guided walkthrough "
                      "(the same worked example, taught step by step with checks) instead of the worked example.", d["reasons"])


class DeliveryScenarios(unittest.TestCase):
    """The delivery decision through the real service (temporary database). Reuses TutorScenarios' set-up and
    helpers without inheriting (and re-running) its tests."""
    setUp, tearDown = TutorScenarios.setUp, TutorScenarios.tearDown
    student, skill, quiz = TutorScenarios.student, TutorScenarios.skill, TutorScenarios.quiz

    # A concept topic with no document at its stage gets the closest one above, and the reason says so; its re-teach
    # never uses a document above its stage (SK009 has documents only at Intermediate)
    def test_concept_reading_above_only_when_none_at_the_stage(self):
        rec = self.student("dsa", [], {"SK009": 1})
        if not any(s["skill_id"] == "SK009" for s in learning.plan(rec, "dsa")["skills"]):
            self.skipTest("SK009 is not in this career's roadmap")
        lesson = learning.open_activity(rec, "dsa", "SK009", "dsa-b1")
        read = next(s for s in lesson["sections"] if s["kind"] == "read_more")
        self.assertEqual(read["resource"]["level"], "Intermediate")
        self.assertIn("Extra reading: no document exists at beginner level, so the closest one, at intermediate level, "
                      "was added.", lesson["personalised"])
        self.assertIn(read["resource"]["url"], [r["url"] for r in lesson["supplementary_resources"]])
        self.quiz(rec, "dsa", "SK009", "dsa-b1", wrong=[q["id"] for q in topic("SK009", "dsa-b1")["quiz"]])
        again = learning.open_activity(rec, "dsa", "SK009", "dsa-b1")
        self.assertNotIn("read_more", [s["kind"] for s in again["sections"]])  # re-teach: at or below Beginner: none
        self.assertFalse(any(n.startswith("Extra reading") for n in again["personalised"]))
        self.assertNotEqual(again["delivery"]["lead"], lesson["delivery"]["lead"])

    # Walkthrough checks are practice only: they never change progress, placement, events, evidence or the plan
    def test_walkthrough_checks_are_never_evidence(self):
        rec = self.student("wk", [], {PF: 1})
        lesson = learning.open_activity(rec, "wk", PF, "pf-b1")
        walk = next(s for s in lesson["sections"] if s["kind"] == "walkthrough")
        self.assertFalse({"answer", "explanation"} & {k for c in walk["checks"] for k in c})   # nothing to cheat with
        before = (repository.topic_progress("wk"), repository.skill_learning("wk"), repository.learning_events("wk"),
                  service.evidence_summary("wk"), learning.plan(rec, "wk")["skills"])
        check = tutor.walkthrough_checks(topic(PF, "pf-b1"))[0]
        right = learning.check_walkthrough(rec, "wk", PF, "pf-b1", check["id"], check["answer"])
        wrong = learning.check_walkthrough(rec, "wk", PF, "pf-b1", check["id"], (check["answer"] + 1) % len(check["options"]))
        shown = learning.check_walkthrough(rec, "wk", PF, "pf-b1", check["id"], reveal=True)
        self.assertEqual((right["correct"], wrong["correct"], shown["revealed"]), (True, False, True))
        self.assertTrue(all(r["practice_only"] for r in (right, wrong, shown)))
        self.assertNotIn("correct_answer", wrong)
        after = (repository.topic_progress("wk"), repository.skill_learning("wk"), repository.learning_events("wk"),
                 service.evidence_summary("wk"), learning.plan(rec, "wk")["skills"])
        self.assertEqual(after, before)
        history = learning.history(rec, "wk")
        self.assertEqual(len(history["walkthrough_attempts"]), 3)
        self.assertFalse(any(a["kind"] == "walkthrough" for a in history["attempts"]))  # not in the graded list
        for call, status in ((lambda: learning.check_walkthrough(rec, "wk", PF, "pf-b1", "pf-b1-w99", 0), 404),
                             (lambda: learning.check_walkthrough(rec, "wk", PF, "pf-b1", check["id"], None), 400),
                             (lambda: learning.check_walkthrough(rec, "someone-else", PF, "pf-b1", check["id"], 0), 403)):
            with self.assertRaises(LearningError) as ctx:
                call()
            self.assertEqual(ctx.exception.status_code, status)

    # The lesson's course matches the skill and stage, and an excluded course is never offered
    def test_lesson_course_matches_the_skill_and_stage(self):
        from app.component04_roadmap.analysis import EXCLUDED_RESOURCES
        rec = self.student("cs", [], {PF: 1}, methods=("online_courses",))
        for skill_id, topic_id, expected in ((PF, "pf-b1", "RS00500"), ("SK017", "html-b1", "RS00141")):
            lesson = learning.open_activity(rec, "cs", skill_id, topic_id)
            course = next(s for s in lesson["sections"] if s["kind"] == "course")
            self.assertEqual((course["resource"]["resource_id"], course["resource"]["level"]), (expected, "Beginner"))
            self.assertNotIn(course["resource"]["resource_id"], EXCLUDED_RESOURCES)
            self.assertIn(expected, [r["resource_id"] for r in lesson["supplementary_resources"]])
            self.assertIn("Preference: your preference for online courses was also considered.", lesson["personalised"])
        eng = service.engine()                                            # RS00499 (Swift) was the naive first pick
        self.assertEqual(eng.level_resource(PF, "course", "Beginner", "at")[0]["resource_id"], "RS00500")
        self.assertEqual(eng.level_resource("SK017", "course", "Intermediate", "at"), (None, None))   # none at that stage
        self.assertEqual(eng.level_resource("SK017", "course", "Intermediate", "down")[1], "Beginner")  # re-teach: below

    # The new progress columns are added to an older database at start-up; existing rows are kept
    def test_progress_columns_are_added_to_an_older_database(self):
        import sqlite3
        path = Path(self.temp.name) / "old.sqlite3"
        old = sqlite3.connect(path)
        old.execute("""CREATE TABLE c4_topic_progress (candidate_id TEXT NOT NULL, skill_id TEXT NOT NULL, topic_id TEXT NOT NULL,
                       state TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, low_attempts INTEGER NOT NULL DEFAULT 0,
                       best_score REAL, last_score REAL, missed_json TEXT NOT NULL DEFAULT '{}', source TEXT,
                       updated_at TEXT NOT NULL, PRIMARY KEY (candidate_id, skill_id, topic_id))""")
        old.execute("INSERT INTO c4_topic_progress (candidate_id, skill_id, topic_id, state, last_score, updated_at) "
                    "VALUES ('old', 'SK001', 'pf-b1', 'needs_revision', 0.2, '2026-01-01')")
        old.commit()
        old.close()
        with patch.dict(os.environ, {"C4_DATABASE_PATH": str(path)}):
            for _ in range(2):                                               # a second start changes nothing
                row = repository.topic_progress("old", PF)["pf-b1"]
            self.assertEqual((row["state"], row["last_score"]), ("needs_revision", 0.2))
            self.assertEqual((row["next_mode"], row["last_lead"], row["avoid_lead"]), (None, None, None))
            self.assertEqual(tutor.lesson_mode(topic(PF, "pf-b1"), row, "Developing"), "foundation")   # legacy fallback


if __name__ == "__main__":
    unittest.main()
