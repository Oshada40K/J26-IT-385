# Owner: Dewmi - Component 04.
"""Batch 4 (React, CI/CD, ETL and Data Pipelines): proofs for every answer that can be computed, and the run /
calculation / structure-only split.

- React: every jsx exercise is RUN by exercise_runner.verify (see test_tutor) with the project's own React 18.3.1 and
  the esbuild that ships with Vite (frontend/node_modules, nothing installed), through node and react-dom/server. This
  file also runs the worked examples and the quiz snippets with a fixed output. Server rendering renders once, so clicks
  and effects are never run: the updater-function and effect/cleanup answers are proven with small models of the
  documented rules (calculation), and the rest is structure only. Skipped as "not verified" when node, react, react-dom
  or esbuild is missing.
- CI/CD: no CI service and no network. cicd-b2's shell exercises are run in GNU bash (Git for Windows on the C4
  author's PC). Everything else is proven on the fixed text: a small YAML-subset parser written for these tests (PyYAML
  is not used), a trigger model with GitHub-style globs, a stage model, graphlib for the job graph, hashlib for cache
  keys, string slicing for SHA tags, and arithmetic for rolling batches and the change failure rate.
- ETL: every python and sql exercise is run; this file also runs the worked examples and checks that the etl-i2 load
  is idempotent. The SQL runner's script mode is used ONLY for exercises whose correct program has more than one
  statement, so every earlier SQL exercise runs exactly as before.
No test uses the internet. Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
    .venv\\Scripts\\python -m unittest tests.component04_roadmap.test_batch4_proofs -v
"""
import hashlib
import json
import math
import re
import sqlite3
import unittest
from fractions import Fraction
from graphlib import CycleError, TopologicalSorter

from app.component04_roadmap import curriculum

from .exercise_runner import (missing_tool, run_jsx, run_python, run_shell, run_sql, shell_safety_problems, sql_is_script,
                              sql_statements)

BANK = curriculum.load()
BATCH4 = {"SK018": "React", "SK032": "CI/CD", "SK047": "ETL and Data Pipelines"}
TOPICS = {t["id"]: t for sid in BATCH4 for t in BANK[sid]}
EXERCISES = {e["id"]: e for t in TOPICS.values() for e in t["exercises"]}
QUESTIONS = {q["id"]: q for t in TOPICS.values() for q in t["quiz"] + t["diagnostic"]}
needs_jsx = unittest.skipIf(missing_tool("jsx"), f"not verified: {missing_tool('jsx')} not installed")
needs_bash = unittest.skipIf(missing_tool("shell"), "not verified: GNU bash not installed")

# How each batch-4 exercise is proven (README, "Batch 4 verification").
RUN = {"react-b1-e1", "react-b1-e2", "react-b1-e3", "react-b2-e1", "react-b2-e2", "react-b2-e3", "react-i1-e1",
       "react-i1-e2", "react-i2-e1", "react-i2-e2", "react-i2-e3", "react-i3-e1", "react-a1-e1", "react-a1-e2",
       "cicd-b2-e1", "cicd-b2-e2", "cicd-b2-e3",
       "etl-b1-e1", "etl-b1-e2", "etl-b1-e3", "etl-b2-e1", "etl-b2-e2", "etl-b2-e3", "etl-i1-e1", "etl-i1-e2", "etl-i1-e3",
       "etl-i2-e1", "etl-i2-e2", "etl-i2-e3", "etl-a1-e1", "etl-a1-e2", "etl-a2-e1", "etl-a2-e2", "etl-a2-e3"}
CALCULATION = {"react-i3-e2", "react-i3-e3",
               "cicd-b1-e1", "cicd-i1-e1", "cicd-i1-e2", "cicd-i2-e1", "cicd-i2-e2", "cicd-i2-e3", "cicd-i3-e1",
               "cicd-a1-e1", "cicd-a1-e2"}
STRUCTURE_ONLY = {"react-i1-e3", "react-a1-e3",
                  "cicd-b1-e2", "cicd-b1-e3", "cicd-i1-e3", "cicd-i3-e2", "cicd-i3-e3", "cicd-a1-e3",
                  "etl-a1-e3"}
SPLIT = {"SK018": (14, 2, 2), "SK032": (3, 9, 6), "SK047": (17, 0, 1)}     # run, calculation, structure only
VIDEOS = {"react-b1": "QqiByoW1eik", "react-b2": "PHaECbrKgs0", "react-i1": "lwFluBLxZdA", "react-i2": "nzPUbRPVp5U",
          "react-i3": "0ZJgIjIuY7U", "react-a1": "FpNfvbNYPsg", "cicd-b1": "wbnOmXWyd9E", "cicd-b2": "0O-Vu6-XRRY",
          "cicd-i1": "T56OFJLid8Y", "cicd-i2": "H28tBI48-Rw", "cicd-i3": "R8_veQiYBjI", "cicd-a1": "Kmi4VfxRsvw",
          "etl-b1": "Va2l0JfySX4", "etl-b2": "q5uM4VKywbA", "etl-i1": "Gax7xO77qA4", "etl-i2": "U61te7ASn0g",
          "etl-a1": "lyiUNmOgDQc", "etl-a2": "6BPN7TnORIc"}


def marked(ex):
    return ex["options"][ex["answer"]]


def marked_question(qid):
    q = QUESTIONS[qid]
    return q["options"][q["answer"]]


def fixed_lines(ex):
    lines = list(ex["lines"])
    lines[ex["answer"]] = ex["fix"]
    return lines


def trailing_comments(code, mark):
    """(the code without its last comment lines, the text of those lines): the output a worked example says it prints."""
    lines = code.splitlines()
    shown = []
    while lines and lines[-1].startswith(mark):
        shown.insert(0, lines.pop()[len(mark):].split("   (")[0].rstrip())
    return "\n".join(lines), shown


class Batch4Split(unittest.TestCase):
    def test_every_exercise_has_one_proof_method_and_the_split_matches(self):
        self.assertEqual(len(EXERCISES), 54)
        self.assertEqual(RUN | CALCULATION | STRUCTURE_ONLY, set(EXERCISES))
        self.assertFalse(RUN & CALCULATION or RUN & STRUCTURE_ONLY or CALCULATION & STRUCTURE_ONLY)
        self.assertEqual({e for e in EXERCISES if EXERCISES[e]["language"] in curriculum.RUNNABLE_LANGUAGES}, RUN)
        for sid, (run, calc, structure) in SPLIT.items():
            ids = {e["id"] for t in BANK[sid] for e in t["exercises"]}
            self.assertEqual((len(ids & RUN), len(ids & CALCULATION), len(ids & STRUCTURE_ONLY)), (run, calc, structure), sid)
        self.assertEqual((len(RUN), len(CALCULATION), len(STRUCTURE_ONLY)), (34, 11, 9))

    def test_videos_are_the_approved_ones_and_marked_author_must_watch(self):
        self.assertEqual({tid: t["video"]["youtube_id"] for tid, t in TOPICS.items()}, VIDEOS)
        for t in TOPICS.values():
            video = t["video"]
            self.assertIs(video.get("author_must_watch"), True, t["id"])
            self.assertNotIn("minutes", video, t["id"])                 # no length until the author has watched it
            self.assertEqual(video["checked_on"], "2026-12-03", t["id"])
        self.assertIn("pandas", TOPICS["etl-i1"]["video"]["why"])     # the video uses pandas; the lesson plain Python
        others = {t["video"]["youtube_id"] for sid, ts in BANK.items() if sid not in BATCH4 for t in ts}
        self.assertFalse(set(VIDEOS.values()) & others)                 # no video is reused from another lesson

    def test_setups_hold_only_data_and_shell_code_is_safe(self):
        for e in EXERCISES.values():
            if e["language"] == "sql":
                self.assertFalse(re.search(r"\b(SELECT|UPDATE|DELETE)\b", e["setup"]), e["id"])   # tables and rows only
            if e["language"] in ("python", "jsx"):
                self.assertNotIn("setup", e, e["id"])                       # the whole program is the student's code
            if e["language"] == "shell":
                for text in (e.get("setup", ""), e.get("code", ""), "\n".join(e.get("lines", [])), e.get("fix", "")):
                    self.assertEqual(shell_safety_problems(text), [], (e["id"], text))
        self.assertEqual(shell_safety_problems(TOPICS["cicd-b2"]["example"]["code"]), [])


class SqlRunnerProofs(unittest.TestCase):
    """The runner's script mode (several statements, the last one's rows) is used only where it is needed."""

    def test_only_the_batch_four_load_exercises_are_scripts(self):
        sql = [e for ts in BANK.values() for t in ts for e in t["exercises"] if e["language"] == "sql"]
        self.assertEqual(len(sql), 18)
        self.assertEqual({e["id"] for e in sql if sql_is_script(e)}, {"etl-i2-e1", "etl-i2-e2", "etl-i2-e3"})
        for e in sql:                                       # every earlier exercise: one statement, run as before
            if not e["id"].startswith("etl-"):
                self.assertFalse(sql_is_script(e), e["id"])

    def test_statements_are_split_safely(self):
        text = "INSERT INTO t VALUES ('a;b'); -- note; not a statement\nSELECT x FROM t WHERE x = 'c;d'"
        self.assertEqual(len(sql_statements(text)), 2)
        self.assertEqual(sql_statements("SELECT 1;"), ["SELECT 1;"])
        self.assertEqual(run_sql("CREATE TABLE t (x TEXT);", "INSERT INTO t VALUES ('a;b');\nSELECT x FROM t;", True), "a;b")
        # The default (single-statement) mode is unchanged: two statements are refused exactly as before.
        self.assertTrue(run_sql("CREATE TABLE t (x TEXT);", "INSERT INTO t VALUES ('a');\nSELECT x FROM t;")
                        .startswith("sqlite error: ProgrammingError"))


# ---------------------------------------------------------------------------------------------- React
def effect_events(values, label="userId", unmount=True):
    """A model of the documented rule: an effect runs after the first render and after every render where a dependency
    changed (compared with Object.is; plain values here); the previous effect's cleanup runs just before, and once more
    when the component is removed. Server rendering cannot run this, so it is calculation, not run."""
    events, last = [], None
    for i, value in enumerate(values):
        events.append(f"Render with {label} {value}")
        if i == 0 or value != values[i - 1]:
            if last is not None:
                events.append(f"Cleanup runs for {label} {last}")
            events.append(f"Effect runs for {label} {value}")
            last = value
    if unmount:
        events += ["Component is removed", f"Cleanup runs for {label} {last}"]
    return events


def apply_updates(start, updates):
    """A model of React's update queue: a value replaces the state; a function receives the latest queued state."""
    state = start
    for update in updates:
        state = update(state) if callable(update) else update
    return state


IMPORT = 'import { renderToStaticMarkup } from "react-dom/server";\n'


@needs_jsx
class ReactProofs(unittest.TestCase):
    def test_worked_examples_print_what_their_comments_say(self):
        tids = [t["id"] for t in BANK["SK018"]]
        programs, expected = [], []
        for tid in tids:
            code, shown = trailing_comments(TOPICS[tid]["example"]["code"], "// ")
            self.assertEqual(TOPICS[tid]["example"]["language"], "jsx")
            self.assertTrue(shown, tid)
            programs.append(code)
            expected.append(shown)
        for tid, got, shown in zip(tids, run_jsx(programs), expected):
            self.assertEqual(got.splitlines(), shown, tid)

    def test_quiz_answers_with_a_fixed_output(self):
        p = lambda body: IMPORT + f"console.log(renderToStaticMarkup({body}));"
        runs = run_jsx([
            p("<p>{3 * 4}</p>"),                                                          # react-b1-q2
            IMPORT + "function A() { return <h1>Title</h1><p>Text</p>; }\nconsole.log(renderToStaticMarkup(<A />));",
            IMPORT + "function Badge() { return <span>New</span>; }\nconsole.log(renderToStaticMarkup(<badge />));",
            "const count = 0;\n" + p('<p>{count && "Has items"}</p>'),                     # react-i2-q2
            IMPORT + "function Hidden() { return null; }\nconsole.log(JSON.stringify(renderToStaticMarkup(<Hidden />)));",
        ])
        self.assertEqual(runs[0], marked_question("react-b1-q2"))
        self.assertEqual(runs[1], "SyntaxError")                                          # react-b1-q3: does not compile
        self.assertTrue(marked_question("react-b1-q3").startswith("The JSX does not compile"))
        self.assertEqual(runs[2], "<badge></badge>")                                      # lower case = an HTML tag
        self.assertEqual(runs[3], marked_question("react-i2-q2"))
        self.assertEqual((runs[4], marked_question("react-i2-d2")), ('""', "Nothing"))
        examples = run_jsx([trailing_comments(TOPICS[t]["example"]["code"], "// ")[0] for t in ("react-b2", "react-i2", "react-a1")])
        self.assertIn("2000 LKR", examples[0])                                            # react-b2-q2: the default
        self.assertTrue(marked_question("react-b2-q2").startswith("LKR"))
        self.assertEqual(str(examples[1].count("<li>")), marked_question("react-i2-q3"))
        self.assertIn('class="btn-light"', examples[2].splitlines()[1])                   # react-a1-q2: outside a Provider
        self.assertTrue(marked_question("react-a1-q2").startswith("The default value"))

    def test_a_run_tells_right_and_wrong_answers_apart(self):
        ex = EXERCISES["react-b2-e3"]                     # the string prop really joins text in React
        self.assertEqual(run_jsx(["\n".join(ex["lines"])]), ["<p>Total: 500300</p>"])


class ReactModelProofs(unittest.TestCase):
    """Clicks and effects cannot be run with server rendering: these are proven with models (calculation)."""

    def test_updater_functions(self):
        self.assertEqual(str(apply_updates(0, [lambda c: c + 1, lambda c: c + 1])), marked_question("react-i1-q3"))
        count = 0
        self.assertEqual(apply_updates(count, [count + 1, count + 1]), 1)               # setCount(count + 1) twice

    def test_effect_runs_and_cleanups(self):
        ex = EXERCISES["react-i3-e2"]
        values = re.findall(r'"(\w+)"', ex["code"].split("query = ", 1)[1])
        self.assertEqual(values, ["lamp", "lamp", "desk", "desk", "lamp"])
        runs = sum(e.startswith("Effect runs") for e in effect_events(values, "query", unmount=False))
        self.assertEqual(str(runs), marked(ex))
        runs = sum(e.startswith("Effect runs") for e in effect_events([1, 1, 2, 2], unmount=False))
        self.assertEqual(str(runs), marked_question("react-i3-q2"))
        ex = EXERCISES["react-i3-e3"]
        self.assertEqual(effect_events([1, 2]), ex["lines"])


# ---------------------------------------------------------------------------------------------- CI/CD
KEY = re.compile(r"^([\w.-]+):(?:\s+(.*))?$")


def _scalar(text):
    text = text.strip()
    if text.startswith("[") and text.endswith("]"):
        inner = text[1:-1].strip()
        return [_scalar(part) for part in inner.split(",")] if inner else []
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "'\"":
        return text[1:-1]
    return text


def parse_yaml(text):
    """The YAML subset used in the CI/CD lessons: nested mappings by indentation, '- ' block lists whose items may be
    mappings, flow lists [a, 'b'], plain or quoted scalars. Written for these tests; it raises on anything else."""
    entries = []
    for raw in text.splitlines():
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        indent, body = len(raw) - len(raw.lstrip(" ")), raw.strip()
        if body.startswith("- "):
            entries.append((indent, None))                                    # an item marker
            entries.append((indent + 2, body[2:]))
        else:
            entries.append((indent, body))

    def parse(pos, indent):
        if entries[pos][1] is None:
            items = []
            while pos < len(entries) and entries[pos] == (indent, None):
                value, pos = parse(pos + 1, indent + 2)
                items.append(value)
            return items, pos
        found = KEY.match(entries[pos][1])
        if not found:
            return _scalar(entries[pos][1]), pos + 1
        mapping = {}
        while pos < len(entries) and entries[pos][0] == indent and entries[pos][1] is not None:
            found = KEY.match(entries[pos][1])
            if not found:
                raise ValueError(f"not in the YAML subset: {entries[pos][1]!r}")
            key, rest = found.groups()
            pos += 1
            if rest:
                mapping[key] = _scalar(rest)
            elif pos < len(entries) and entries[pos][0] > indent:
                mapping[key], pos = parse(pos, entries[pos][0])
            else:
                mapping[key] = None
        return mapping, pos

    value, pos = parse(0, entries[0][0])
    if pos != len(entries):
        raise ValueError("indentation does not fit the YAML subset")
    return value


def glob(pattern):
    """GitHub-style glob: ** matches any characters, * any characters except /."""
    out = ""
    for part in re.split(r"(\*\*|\*)", pattern):
        out += ".*" if part == "**" else "[^/]*" if part == "*" else re.escape(part)
    return re.compile(out)


def matches(name, patterns):
    return any(glob(p).fullmatch(name) for p in patterns)


def starts_workflow(on, event, branch, files):
    """A model of the documented trigger rules (branch = the target branch for pull_request)."""
    if event not in on:
        return False
    rules = on[event] or {}
    if "branches" in rules and not matches(branch, rules["branches"]):
        return False
    if "branches-ignore" in rules and matches(branch, rules["branches-ignore"]):
        return False
    if "paths" in rules and not any(matches(f, rules["paths"]) for f in files):
        return False
    if "paths-ignore" in rules and all(matches(f, rules["paths-ignore"]) for f in files):
        return False
    return True


def stage_results(log):
    """{stage: result} from a fixed pipeline log; after the first failure the later stages are skipped (the model)."""
    out, failed = {}, False
    for name, result in re.findall(r"^  (\w+)\s+(passed|failed|skipped|\?)", log, re.M):
        out[name] = "skipped" if failed else result
        failed = failed or result == "failed"
    return out


def job_rounds(needs):
    sorter = TopologicalSorter(needs)
    sorter.prepare()
    rounds = []
    while sorter.is_active():
        ready = sorted(sorter.get_ready())
        rounds.append(ready)
        sorter.done(*ready)
    return rounds


def job_outcomes(needs, known):
    """A job runs only when every job it needs succeeded; otherwise it is skipped (the documented default)."""
    out = dict(known)
    for job in TopologicalSorter(needs).static_order():
        if job not in out:
            out[job] = "runs" if all(out[n] in ("passed", "runs") for n in needs.get(job, [])) else "skipped"
    return out


def cache_key(prefix, pattern, files):
    """hashFiles in a model: a hash of the matching files' contents (here one file)."""
    return prefix + hashlib.sha256("".join(files[name] for name in sorted(files) if name == pattern).encode()).hexdigest()


class CicdProofs(unittest.TestCase):
    def test_stage_model(self):
        self.assertEqual(stage_results(EXERCISES["cicd-b1-e1"]["code"])["package"], "skipped")
        self.assertEqual(stage_results(EXERCISES["cicd-b1-e1"]["code"])["deploy"], "skipped")
        self.assertEqual(marked(EXERCISES["cicd-b1-e1"]), "Both are skipped")
        first, second = TOPICS["cicd-b1"]["example"]["code"].split("\n\n")
        self.assertEqual(stage_results(first), {"build": "passed", "test": "failed", "deploy": "skipped"})
        self.assertEqual(set(stage_results(second).values()), {"passed"})
        self.assertTrue(marked_question("cicd-b1-q3").startswith("The test stage failed"))

    def test_yaml_parser_reads_every_workflow_in_the_lessons(self):
        example = parse_yaml(TOPICS["cicd-i2"]["example"]["code"])
        self.assertEqual(list(example["jobs"]), ["lint", "build", "test", "deploy"])
        self.assertEqual(example["jobs"]["build"]["steps"][1]["with"]["key"], "npm-${{ hashFiles('package-lock.json') }}")
        self.assertEqual(example["jobs"]["deploy"]["needs"], ["lint", "test"])
        with self.assertRaises(ValueError):                                        # a dedent to no earlier level
            parse_yaml("on:\n  push:\n    branches: [main]\n   pull_request:")
        self.assertEqual(parse_yaml("on:\n  push:\n   branches: [main]")["on"]["push"]["branches"], ["main"])   # 3 spaces is valid

    def test_triggers_and_filters(self):
        yaml_part, events = TOPICS["cicd-i1"]["example"]["code"].split("\n\n")
        on = parse_yaml(yaml_part)["on"]
        for line in events.splitlines():
            text, result = (part.strip() for part in line.split("->"))
            push = re.fullmatch(r"push to (\S+), changed (?:only )?(\S+)", text)
            if push:
                got = starts_workflow(on, "push", push.group(1), [push.group(2)])
            else:
                target = re.fullmatch(r"pull request into (\S+) from \S+", text).group(1)
                got = starts_workflow(on, "pull_request", target, ["src/app.js"])
            self.assertEqual(got, result == "runs", line)
        ex = EXERCISES["cicd-i1-e1"]
        on = parse_yaml(ex["code"])["on"]
        starting = []
        for option in ex["options"]:
            branch, changed = re.fullmatch(r"Branch (\S+), changed (?:only )?(\S+)", option).groups()
            if starts_workflow(on, "push", branch, [changed]):
                starting.append(option)
        self.assertEqual(starting, [marked(ex)])
        ex = EXERCISES["cicd-i1-e2"]
        original, repaired = parse_yaml("\n".join(ex["lines"]))["on"], parse_yaml("\n".join(fixed_lines(ex)))["on"]
        self.assertFalse(starts_workflow(original, "pull_request", "main", ["src/app.js"]))
        self.assertTrue(starts_workflow(repaired, "pull_request", "main", ["src/app.js"]))
        self.assertTrue(starts_workflow(original, "push", "main", ["src/app.js"]))
        self.assertFalse(matches("release/2026/12", ["release/*"]))                    # cicd-i1-q2
        self.assertTrue(matches("release/2026/12", ["release/**"]))
        self.assertTrue(marked_question("cicd-i1-q2").startswith("No"))
        self.assertIn("workflow_dispatch", parse_yaml(EXERCISES["cicd-i1-e3"]["code"].replace("____", "workflow_dispatch"))["on"])

    def test_job_graph_skips_and_cache_keys(self):
        jobs = parse_yaml(EXERCISES["cicd-i2-e1"]["code"])["jobs"]
        rounds = job_rounds({name: job.get("needs", []) for name, job in jobs.items()})
        self.assertEqual(rounds, [["setup"], ["e2e", "unit"], ["report"]])
        self.assertEqual([" and ".join(sorted(r, reverse=True)) for r in rounds if len(r) > 1], [marked(EXERCISES["cicd-i2-e1"])])
        example = parse_yaml(TOPICS["cicd-i2"]["example"]["code"])["jobs"]
        needs = {name: job.get("needs", []) for name, job in example.items()}
        self.assertEqual(job_rounds(needs)[0], ["build", "lint"])                      # the two jobs that start together
        before = set()
        stack = list(needs["deploy"])
        while stack:
            job = stack.pop()
            before.add(job)
            stack += needs[job]
        self.assertEqual(before, {"lint", "test", "build"})                           # cicd-i2-q2
        self.assertTrue(marked_question("cicd-i2-q2").startswith("lint, build and test"))
        ex = EXERCISES["cicd-i2-e2"]
        rows = [re.split(r"\s{2,}", line.strip()) for line in ex["code"].splitlines()[1:]]
        table_needs = {job: [] if n == "-" else [x.strip() for x in n.split(",")] for job, n, _ in rows}
        known = {job: result for job, _, result in rows if result != "?"}
        outcome = job_outcomes(table_needs, known)
        self.assertEqual(f"deploy is {outcome['deploy']}; notify {outcome['notify']}", marked(ex))
        self.assertEqual(job_outcomes({"build": [], "test": ["build"]}, {"build": "failed"})["test"], "skipped")   # i2-d2
        files = {"package-lock.json": '{"lodash": "4.17.21"}', "README.md": "Shop"}
        pattern = EXERCISES["cicd-i2-e3"]["answers"][0]
        key = cache_key("npm-", pattern, files)
        self.assertEqual(key, cache_key("npm-", pattern, dict(files, **{"README.md": "Shop, now with a logo"})))
        self.assertNotEqual(key, cache_key("npm-", pattern, dict(files, **{"package-lock.json": '{"lodash": "4.17.22"}'})))
        self.assertEqual(cache_key("npm-", "README.md", files),                        # keyed on README: blind to a new dependency
                         cache_key("npm-", "README.md", dict(files, **{"package-lock.json": "{}"})))
        step_key = example["build"]["steps"][1]["with"]["key"]
        self.assertEqual(re.search(r"hashFiles\('([^']+)'\)", step_key).group(1), pattern)   # cicd-i2-q3
        self.assertTrue(marked_question("cicd-i2-q3").startswith("Yes"))

    def test_image_tags_and_push_conditions(self):
        ex = EXERCISES["cicd-i3-e1"]
        sha = re.search(r"GITHUB_SHA=(\w+)", ex["code"]).group(1)
        self.assertEqual(marked(ex), f"ghcr.io/acme/shop:{sha[:7]}")
        yaml_part, last = TOPICS["cicd-i3"]["example"]["code"].split("\n\n")
        sha, tag = re.fullmatch(r"Commit (\w+) on main -> pushes (\S+)", last).groups()
        self.assertEqual(tag, f"ghcr.io/acme/shop:{sha[:7]}")
        steps = parse_yaml(yaml_part)["jobs"]["image"]["steps"]
        condition = lambda step, ref: "if" not in step or (
            re.fullmatch(r"github\.ref == '([^']+)'", step["if"]).group(1) == ref)
        publishing = [s for s in steps if "docker push" in s.get("run", "") or "login-action" in s.get("uses", "")]
        self.assertEqual(len(publishing), 2)
        self.assertFalse(any(condition(s, "refs/pull/12/merge") for s in publishing))   # cicd-i3-q3
        self.assertTrue(all(condition(s, "refs/heads/main") for s in publishing))
        self.assertTrue(marked_question("cicd-i3-q3").startswith("The image is built and tested but not pushed"))
        self.assertTrue(all(condition(s, "refs/pull/12/merge") for s in steps if s not in publishing))
        self.assertTrue(next(s for s in steps if "with" in s)["with"]["password"].startswith("${{ secrets."))

    @needs_bash
    def test_sha_slicing_agrees_with_bash(self):
        ex = EXERCISES["cicd-i3-e1"]
        sha = re.search(r"GITHUB_SHA=(\w+)", ex["code"]).group(1)
        self.assertEqual(run_shell(None, [f'GITHUB_SHA={sha}\necho "ghcr.io/acme/shop:${{GITHUB_SHA::7}}"'])[0], marked(ex))

    def test_deployments_and_dora(self):
        ex = EXERCISES["cicd-a1-e1"]
        n, size = map(int, re.findall(r"\d+", ex["code"]))
        self.assertEqual(marked(ex), str(math.ceil(n / size)))
        code = TOPICS["cicd-a1"]["example"]["code"]
        n, size = map(int, re.search(r"(\d+) instances, at most (\d+)", code).groups())
        self.assertEqual(len(re.findall(r"batch \d+:", code)), math.ceil(n / size))
        self.assertIn(f"-> {math.ceil(n / size)} batches", code)
        self.assertEqual(marked_question("cicd-a1-q3"), str(math.ceil(20 / 4)))
        pct = lambda failed, total: f"{Fraction(failed, total) * 100:.0f}%"
        log = EXERCISES["cicd-a1-e2"]["code"].splitlines()
        self.assertEqual(marked(EXERCISES["cicd-a1-e2"]), pct(sum("caused incident" in line for line in log), len(log)))
        self.assertIn(f"= 6 / 40 = {pct(6, 40)}", code)
        self.assertEqual(marked_question("cicd-a1-d1"), pct(5, 50))
        limit = float(re.search(r"error-rate limit ([\d.]+)%", code).group(1))
        steps = [(share, float(rate)) for share, rate in re.findall(r"at (\d+)%: error rate ([\d.]+)%", code)]
        stopped_at = next(share for share, rate in steps if rate > limit)
        self.assertEqual(stopped_at, "25")
        self.assertIn(f"at {stopped_at}%: error rate", next(line for line in code.splitlines() if "stop" in line))


@needs_bash
class CicdShellProofs(unittest.TestCase):
    def test_worked_example_and_quiz_commands(self):
        runs = run_shell(None, [TOPICS["cicd-b2"]["example"]["code"], "set -e; echo A; false; echo B",
                                "false && echo deploy\necho end"])
        self.assertEqual(runs[0].splitlines(), ["build output found", "missing.js not found (exit code 1)", "step 1",
                                                "the step script exited with 1"])
        self.assertEqual(runs[1], marked_question("cicd-b2-q2"))                       # A
        self.assertEqual(runs[2], "end")                                               # cicd-b2-d2: deploy did not run


# ---------------------------------------------------------------------------------------------- ETL
class EtlProofs(unittest.TestCase):
    def test_python_worked_examples_print_what_their_comments_say(self):
        tids = ("etl-b1", "etl-b2", "etl-i1", "etl-a1", "etl-a2")
        pairs = [trailing_comments(TOPICS[t]["example"]["code"], "# ") for t in tids]
        for tid, got, (_, shown) in zip(tids, run_python([code for code, _ in pairs]), pairs):
            self.assertEqual(TOPICS[tid]["example"]["language"], "python")
            self.assertEqual(got.splitlines(), shown, tid)

    def test_sql_worked_example_and_idempotent_load(self):
        code, shown = trailing_comments(TOPICS["etl-i2"]["example"]["code"], "-- ")
        statements = sql_statements(code)
        load = [s for s in statements if s.startswith(("INSERT INTO products (", "UPDATE watermark"))]
        self.assertEqual(len(load), 2)
        db = sqlite3.connect(":memory:")
        try:
            for statement in statements[:-1]:
                db.execute(statement)
            first = db.execute(statements[-1]).fetchall()
            for statement in load:                                                      # run the load a second time
                db.execute(statement)
            second = db.execute(statements[-1]).fetchall()
            watermark = db.execute("SELECT last_loaded FROM watermark").fetchone()[0]
        finally:
            db.close()
        self.assertEqual("; ".join(", ".join(map(str, row)) for row in first), shown[0])
        self.assertEqual(first, second)                                                  # etl-i2-q1: idempotent
        self.assertEqual(watermark, "2026-11-02")
        selected = run_sql(code.split("\n\nINSERT INTO products (")[0],
                           "SELECT name FROM staging WHERE updated_at > (SELECT last_loaded FROM watermark) ORDER BY name;")
        self.assertEqual(selected, "Desk; Lamp")                                         # etl-i2-q3: the two newer rows
        self.assertTrue(marked_question("etl-i2-q3").startswith("The two rows updated on 2026-11-02"))
        refused = run_sql("CREATE TABLE t (id INTEGER, v INTEGER);",
                          "INSERT INTO t VALUES (1, 2) ON CONFLICT (id) DO UPDATE SET v = excluded.v;")
        self.assertTrue(refused.startswith("sqlite error"))                             # etl-i2-d2: needs a key
        self.assertIn("PRIMARY KEY or UNIQUE", marked_question("etl-i2-d2"))

    def test_quiz_answers_with_a_fixed_output(self):
        runs = run_python([
            "import csv, io\nprint(type(next(csv.DictReader(io.StringIO('a\\n42\\n')))['a']).__name__)",   # etl-b2-q1
            "import json\nprint(json.loads('[1, 2, 3]') == [1, 2, 3])",                                     # etl-b2-q3
            "print(repr(' Colombo '.strip().lower()))",                                                     # etl-i1-q3
            "ids = [3, 5, 5, 8]\nprint(len(set(ids)) == len(ids))",                                         # etl-a2-q1
            "from graphlib import TopologicalSorter\nTopologicalSorter({'a': ['b'], 'b': ['a']}).prepare()",  # etl-a1-q1
            trailing_comments(TOPICS["etl-b1"]["example"]["code"], "# ")[0],
            trailing_comments(TOPICS["etl-i1"]["example"]["code"], "# ")[0],
            trailing_comments(TOPICS["etl-a1"]["example"]["code"], "# ")[0],
        ])
        self.assertEqual(runs[0], marked_question("etl-b2-q1"))
        self.assertEqual(runs[1], "True")
        self.assertEqual(runs[2], marked_question("etl-i1-q3"))
        self.assertEqual(runs[3], "False")
        self.assertTrue(marked_question("etl-a2-q1").startswith("No"))
        self.assertEqual(runs[4], CycleError.__name__)
        self.assertEqual(runs[5].split()[0], "2")                                       # etl-b1-q3: 2 rows loaded
        self.assertTrue(marked_question("etl-b1-q3").startswith("The transform drops the row with no amount"))
        self.assertIn("'order_id': 1, 'email': 'ama@shop.lk', 'qty': 3", runs[6])       # etl-i1-q2: the later row
        self.assertTrue(marked_question("etl-i1-q2").startswith("3"))
        first_round = runs[7].splitlines()[0]
        self.assertEqual(first_round, "1 ['extract_customers', 'extract_orders']")       # etl-a1-q2
        self.assertEqual(marked_question("etl-a1-q2"), "extract_orders and extract_customers")
        self.assertEqual(marked_question("etl-i1-d1"), str(100 - 92))
        self.assertEqual(marked_question("etl-a1-d1"), str(2 ** 3))
        self.assertEqual(marked_question("etl-a2-q2"), "No" if 30 > 24 else "Yes")


if __name__ == "__main__":
    unittest.main()
