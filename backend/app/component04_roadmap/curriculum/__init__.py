# Owner: Dewmi - Component 04.
"""Curated lesson bank for the adaptive tutor.

Each skill module defines SKILL_ID and TOPICS (a list of topic dicts). Every topic has a stage (Beginner / Intermediate /
Advanced), in-skill prerequisites (requires), the lesson parts (objective, main idea, explanation, foundation steps for
learners who need more support, a challenge for experienced learners, a worked example, career examples, key ideas,
common mistakes, practice, a practical task with a self-check rubric, a link to the next step), quiz questions and
diagnostic questions. validate_topic() checks the structure, so a broken lesson is rejected at start-up and AI-generated
lessons can be checked with the same rules.
"""
import re

from . import (aws, cicd, cloud, docker, dsa, etl, git, html_css, java, javascript, kubernetes, linux, networking, oop,
               programming_fundamentals, python, react, rest_api, spring_boot, sql, terraform, typescript)
from .enrichment import ENRICHMENT
from ..delivery import DELIVERY_TYPES

STAGES = ("Beginner", "Intermediate", "Advanced")
QUESTION_TYPES = ("single", "multi", "short")
REQUIRED_TOPIC_KEYS = ("id", "title", "stage", "requires", "objective", "main_idea", "explanation", "foundation", "challenge",
                       "example", "key_ideas", "mistakes", "practice", "practical", "next_link", "quiz", "diagnostic")
MODULES = (programming_fundamentals, python, sql, git, oop, dsa, html_css, javascript, java, linux, networking, cloud,
           rest_api, aws, docker, react, etl, cicd, typescript, kubernetes, spring_boot, terraform)


class CurriculumError(ValueError):
    pass


def validate_question(q, where):
    for key in ("id", "type", "prompt", "answer", "explanation", "concept"):
        if not q.get(key) and q.get(key) != 0:
            raise CurriculumError(f"{where}: question is missing '{key}'")
    kind = q["type"]
    if kind not in QUESTION_TYPES:
        raise CurriculumError(f"{where}/{q['id']}: unknown type {kind}")
    if kind in ("single", "multi"):
        options = q.get("options") or []
        if len(options) < 2 or len(set(options)) != len(options):
            raise CurriculumError(f"{where}/{q['id']}: needs two or more distinct options")
        answers = [q["answer"]] if kind == "single" else q["answer"]
        if kind == "single" and not isinstance(q["answer"], int):
            raise CurriculumError(f"{where}/{q['id']}: single answer must be one option index")
        if kind == "multi" and (not isinstance(q["answer"], list) or not q["answer"]):
            raise CurriculumError(f"{where}/{q['id']}: multi answer must be a non-empty list of indexes")
        if any(not isinstance(a, int) or not 0 <= a < len(options) for a in answers):
            raise CurriculumError(f"{where}/{q['id']}: answer index out of range")
        for idx in (q.get("why_wrong") or {}):
            if idx in answers or not 0 <= int(idx) < len(options):
                raise CurriculumError(f"{where}/{q['id']}: why_wrong must refer to a wrong option")
    else:   # short answer: answer = list of keyword groups; each group needs one match
        if not isinstance(q["answer"], list) or not all(isinstance(g, list) and g for g in q["answer"]) or not q.get("sample_answer"):
            raise CurriculumError(f"{where}/{q['id']}: short answers need keyword groups and a sample_answer")


def validate_topic(topic, skill_id="?"):
    where = f"{skill_id}/{topic.get('id', '?')}"
    missing = [k for k in REQUIRED_TOPIC_KEYS if k not in topic]
    if missing:
        raise CurriculumError(f"{where}: missing {missing}")
    if topic["stage"] not in STAGES:
        raise CurriculumError(f"{where}: stage must be one of {STAGES}")
    if "delivery_type" in topic and topic["delivery_type"] not in DELIVERY_TYPES:   # required for curated topics (load)
        raise CurriculumError(f"{where}: delivery_type must be one of {DELIVERY_TYPES}")
    if len(topic["quiz"]) < 3 or len(topic["diagnostic"]) < 2:
        raise CurriculumError(f"{where}: needs at least 3 quiz and 2 diagnostic questions")
    if not topic["example"].get("code") or not topic["example"].get("steps"):
        raise CurriculumError(f"{where}: the worked example needs code and steps")
    if not topic["practical"].get("task") or not topic["practical"].get("rubric"):
        raise CurriculumError(f"{where}: the practical task needs a task and a rubric")
    for q in topic["quiz"] + topic["diagnostic"]:
        validate_question(q, where)
    validate_enrichment(topic, where)
    return topic


def validate_skill(skill_id, topics):
    if not isinstance(topics, list) or not topics or not all(isinstance(t, dict) for t in topics):
        raise CurriculumError(f"{skill_id}: topics must be a non-empty list of objects")
    for t in topics:                                         # structure first, so malformed (e.g. AI) input is rejected cleanly
        validate_topic(t, skill_id)
    ids = [t["id"] for t in topics]
    if len(ids) != len(set(ids)):
        raise CurriculumError(f"{skill_id}: duplicate topic ids")
    qids = [q["id"] for t in topics for q in t["quiz"] + t["diagnostic"]]
    if len(qids) != len(set(qids)):
        raise CurriculumError(f"{skill_id}: duplicate question ids")
    order = {t: i for i, t in enumerate(ids)}
    for t in topics:
        for r in t["requires"]:
            if r not in order or order[r] >= order[t["id"]]:
                raise CurriculumError(f"{skill_id}/{t['id']}: prerequisite {r} must be an earlier topic of the same skill")
    stages = [STAGES.index(t["stage"]) for t in topics]
    if stages != sorted(stages):
        raise CurriculumError(f"{skill_id}: topics must be ordered Beginner -> Intermediate -> Advanced")
    return topics


ENRICHMENT_KEYS = ("from_zero", "memory_trick", "career_hack", "recall", "video", "exercises")
YOUTUBE_ID = re.compile(r"[A-Za-z0-9_-]{11}")
EXERCISE_TYPES = ("predict_output", "fill_blank", "find_bug", "order_steps")
EXERCISE_LANGUAGES = ("python", "sql", "javascript", "java", "html", "css", "bash", "shell", "text", "jsx", "typescript")
RUNNABLE_LANGUAGES = ("python", "sql", "javascript", "java", "shell", "jsx", "typescript")   # checked by running the code
    # in the tests (node / java for JavaScript / Java, GNU bash for the shell exercises, node with the frontend's own React
    # and esbuild for the React lessons' jsx, node after esbuild REMOVES the types for typescript: types are NOT checked);
    # html, css, bash (Git lessons) and text by structure only (batch-2 to batch-5 text exercises with a computable answer
    # are proven in tests/component04_roadmap/test_batch2_proofs.py, test_batch3_proofs.py, test_batch4_proofs.py and
    # test_batch5_proofs.py)
BLANK = "____"


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def validate_exercise(ex, where):
    """One interactive practice exercise (practice only: never graded as evidence). Raises CurriculumError."""
    if not isinstance(ex, dict):
        raise CurriculumError(f"{where}: each exercise must be an object")
    eid = ex.get("id")
    if not _text(eid):
        raise CurriculumError(f"{where}: an exercise is missing its 'id'")
    at = f"{where}/{eid}"
    kind, language = ex.get("type"), ex.get("language")
    if kind not in EXERCISE_TYPES:
        raise CurriculumError(f"{at}: type must be one of {EXERCISE_TYPES}")
    if language not in EXERCISE_LANGUAGES:
        raise CurriculumError(f"{at}: language must be one of {EXERCISE_LANGUAGES}")
    for key in ("prompt", "explanation", "hint"):
        if not _text(ex.get(key)):
            raise CurriculumError(f"{at}: '{key}' must be a non-empty text")
    runnable = language in RUNNABLE_LANGUAGES
    if language == "sql" and not _text(ex.get("setup")):
        raise CurriculumError(f"{at}: SQL exercises need a 'setup' script (tables and rows)")
    if "setup" in ex and not _text(ex["setup"]):
        raise CurriculumError(f"{at}: 'setup' must be a non-empty text")
    if "ignore_case" in ex and not isinstance(ex["ignore_case"], bool):
        raise CurriculumError(f"{at}: 'ignore_case' must be true or false")
    if kind == "predict_output":
        options = ex.get("options")
        if not _text(ex.get("code")):
            raise CurriculumError(f"{at}: predict_output needs 'code'")
        if (not isinstance(options, list) or len(options) < 3 or not all(_text(o) for o in options)
                or len(set(options)) != len(options)):
            raise CurriculumError(f"{at}: predict_output needs three or more distinct text options")
        if not isinstance(ex.get("answer"), int) or isinstance(ex["answer"], bool) or not 0 <= ex["answer"] < len(options):
            raise CurriculumError(f"{at}: answer must be the index of the correct option")
    elif kind == "fill_blank":
        code, answers = ex.get("code"), ex.get("answers")
        if not _text(code) or code.count(BLANK) != 1:
            raise CurriculumError(f"{at}: fill_blank code must contain exactly one {BLANK}")
        if (not isinstance(answers, list) or not 1 <= len(answers) <= 5
                or not all(_text(a) and len(a) <= 80 and BLANK not in a for a in answers)):
            raise CurriculumError(f"{at}: fill_blank needs 1-5 accepted answers (short texts)")
    else:
        lines = ex.get("lines")
        low, high = (3, 16) if kind == "find_bug" else (3, 8)
        if not isinstance(lines, list) or not low <= len(lines) <= high or not all(_text(x) for x in lines):
            raise CurriculumError(f"{at}: {kind} needs {low}-{high} non-empty lines")
        if kind == "order_steps" and len(set(lines)) != len(lines):   # the student's order is sent back as line texts
            raise CurriculumError(f"{at}: order_steps lines must be distinct")
        if kind == "find_bug":
            if not isinstance(ex.get("answer"), int) or isinstance(ex["answer"], bool) or not 0 <= ex["answer"] < len(lines):
                raise CurriculumError(f"{at}: answer must be the index of the wrong line")
            if lines.count(lines[ex["answer"]]) != 1:
                raise CurriculumError(f"{at}: the wrong line must appear only once, so the answer is not ambiguous")
            if runnable and (not _text(ex.get("fix")) or ex["fix"] == lines[ex["answer"]]):
                raise CurriculumError(f"{at}: runnable find_bug needs a 'fix' that differs from the wrong line")
    if runnable and kind != "predict_output" and not isinstance(ex.get("expected_output"), str):
        raise CurriculumError(f"{at}: runnable {kind} exercises need 'expected_output' so the answer can be checked by running it")
    return ex


def validate_exercises(exercises, where):
    if not isinstance(exercises, list) or not 2 <= len(exercises) <= 3:
        raise CurriculumError(f"{where}: 'exercises' must be a list of 2-3 exercises")
    for ex in exercises:
        validate_exercise(ex, where)
    ids = [ex["id"] for ex in exercises]
    if len(set(ids)) != len(ids):
        raise CurriculumError(f"{where}: duplicate exercise ids")
    topic_id = where.rsplit("/", 1)[-1]
    if any(not i.startswith(f"{topic_id}-e") for i in ids):
        raise CurriculumError(f"{where}: exercise ids must start with '{topic_id}-e'")


def validate_enrichment(topic, where):
    """Optional lecture-style parts (from_zero, memory_trick, career_hack, recall, video, exercises). Checked when present."""
    if "exercises" in topic:
        validate_exercises(topic["exercises"], where)
    for key in ("from_zero", "memory_trick", "career_hack"):
        if key in topic and (not isinstance(topic[key], str) or not topic[key].strip()):
            raise CurriculumError(f"{where}: '{key}' must be a non-empty text")
    for item in topic.get("recall") or []:
        if not isinstance(item, dict) or not item.get("q") or not item.get("a"):
            raise CurriculumError(f"{where}: each recall item needs a question 'q' and an answer 'a'")
    if "video" in topic:
        video = topic["video"]
        if not isinstance(video, dict) or not isinstance(video.get("youtube_id"), str) or not YOUTUBE_ID.fullmatch(video["youtube_id"]):
            raise CurriculumError(f"{where}: the video needs a valid 11-character 'youtube_id'")
        for key in ("title", "channel", "why"):
            if not isinstance(video.get(key), str) or not video[key].strip():
                raise CurriculumError(f"{where}: the video's '{key}' must be a non-empty text")


def load():
    """{skill_id: [topic, ...]} for every curated skill, validated, with the lecture-style parts merged in."""
    bank, ids = {}, set()
    for module in MODULES:
        topics = [dict(t, **ENRICHMENT.get(t["id"], {})) for t in module.TOPICS]
        for t in topics:
            validate_enrichment(t, f"{module.SKILL_ID}/{t['id']}")
            if t.get("delivery_type") not in DELIVERY_TYPES:      # author-assigned for every curated topic (delivery.py)
                raise CurriculumError(f"{module.SKILL_ID}/{t['id']}: curated topics need a delivery_type, one of {DELIVERY_TYPES}")
        bank[module.SKILL_ID] = validate_skill(module.SKILL_ID, topics)
        ids.update(t["id"] for t in topics)
    unknown = set(ENRICHMENT) - ids
    if unknown:
        raise CurriculumError(f"enrichment for unknown topics: {sorted(unknown)}")
    return bank
