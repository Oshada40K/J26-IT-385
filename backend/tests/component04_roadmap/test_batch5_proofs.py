# Owner: Dewmi - Component 04.
"""Batch 5 (TypeScript, Kubernetes, Spring Boot, Terraform): proofs for every answer that can be computed, the run /
calculation / structure-only split, and a deliberately wrong answer for EVERY exercise that the check must catch.

- TypeScript: every typescript exercise is RUN by exercise_runner.verify (see test_tutor): the esbuild that ships with
  the frontend's Vite (frontend/node_modules, nothing installed) REMOVES the types and node runs the program. Types are
  NOT checked (esbuild does not check them, and the typescript package is not installed), so only runtime behaviour is
  proven; this file shows that limitation with a program that has a type error and still runs. The exercises about what
  tsc rejects are "text" and checked by structure only. Skipped as "not verified" when node or esbuild is missing.
- Kubernetes: no cluster, no kubectl, no network. Manifests are read with the YAML-subset parser written for the batch-4
  tests (imported from test_batch4_proofs; PyYAML is not used) and checked with small models of documented rules:
  desired against actual Pods, the READY column, the apiVersion of each kind, rolling-update limits (maxSurge rounds up,
  maxUnavailable rounds down), label selectors, port / targetPort, the NodePort range, CPU and memory quantities,
  limits against requests, base64 Secret values and the HPA formula. These are calculations, not a cluster.
- Spring Boot: the Spring framework is NOT run (it is not a project dependency and nothing is downloaded). The java
  exercises that are RUN by exercise_runner.verify (JavaExerciseRunner) are PLAIN JAVA: constructor injection, Optional,
  validation rules and exception-to-status mapping without any Spring class; spring-b2's worked example (plain Java) is
  run here too. Spring's own behaviour is proven by calculation with models of documented rules: component scanning by
  package, conditional auto-configuration, a bean graph (graphlib finds the cycle), request-mapping matching (404 / 405),
  property precedence with relaxed binding, @Value placeholders with defaults, and derived query names turned into SQL
  by a small model and run on in-memory SQLite. Skipped as "not verified" when java/javac is missing.
- Terraform: no terraform binary, no cloud, no network, and NO HCL engine. Models of single documented rules are
  applied to the fixed text shown: plan symbols and the summary line, references between resource addresses (graphlib
  for the order), undeclared references, variable precedence, declared locals and module outputs, drift, addresses in
  state against the configuration, count indexes and for_each keys, and the ~> version constraint.
- Wrong answers: run exercises - the runner must report a problem when the wrong answer is used as the key;
  calculation exercises - the model's check must reject it; structure-only exercises - only the server's grader
  (tutor.check_exercise) rejects it, which proves the grader compares with the key, NOT that the key is right.
No test uses the internet. Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
    .venv\\Scripts\\python -m unittest tests.component04_roadmap.test_batch5_proofs -v
"""
import base64
import json
import math
import re
import sqlite3
import unittest
from graphlib import CycleError, TopologicalSorter

from app.component04_roadmap import curriculum, tutor

from .exercise_runner import TS_HARNESS, JSX_HARNESS, missing_tool, run_java, run_typescript, verify
from .test_batch4_proofs import job_rounds, parse_yaml, trailing_comments

BANK = curriculum.load()
BATCH5 = {"SK005": "TypeScript", "SK031": "Kubernetes", "SK022": "Spring Boot", "SK033": "Terraform"}
TOPICS = {t["id"]: t for sid in BATCH5 for t in BANK[sid]}
EXERCISES = {e["id"]: e for t in TOPICS.values() for e in t["exercises"]}
QUESTIONS = {q["id"]: q for t in TOPICS.values() for q in t["quiz"] + t["diagnostic"]}
needs_ts = unittest.skipIf(missing_tool("typescript"), f"not verified: {missing_tool('typescript')} not installed")
needs_java = unittest.skipIf(missing_tool("java"), f"not verified: {missing_tool('java')} not installed")

# How each batch-5 exercise is proven (README, "Batch 5 verification").
RUN = {"ts-b1-e1", "ts-b1-e3", "ts-b2-e1", "ts-b2-e2", "ts-i1-e1", "ts-i1-e2", "ts-i1-e3", "ts-i2-e1", "ts-i2-e2",
       "ts-i2-e3", "ts-i3-e1", "ts-i3-e2", "ts-i3-e3", "ts-a1-e1",
       "spring-b2-e1", "spring-b2-e2", "spring-i1-e2", "spring-i2-e2", "spring-i3-e3", "spring-a1-e1", "spring-a1-e2"}
CALCULATION = {"k8s-b1-e1", "k8s-b2-e1", "k8s-b2-e3", "k8s-i1-e1", "k8s-i1-e2", "k8s-i2-e1", "k8s-i2-e2", "k8s-i2-e3",
               "k8s-i3-e1", "k8s-i3-e2", "k8s-i3-e3", "k8s-a1-e1",
               "spring-b1-e1", "spring-b1-e3", "spring-b2-e3", "spring-i1-e1", "spring-i2-e1", "spring-i2-e3",
               "spring-i3-e1", "spring-i3-e2",
               "tf-b1-e1", "tf-b2-e1", "tf-b2-e2", "tf-b2-e3", "tf-i1-e1", "tf-i1-e2", "tf-i2-e1", "tf-i2-e3", "tf-i3-e1",
               "tf-i3-e2", "tf-i3-e3", "tf-a1-e1"}
STRUCTURE_ONLY = {"ts-b1-e2", "ts-b2-e3", "ts-a1-e2", "ts-a1-e3",
                  "k8s-b1-e2", "k8s-b1-e3", "k8s-b2-e2", "k8s-i1-e3", "k8s-a1-e2", "k8s-a1-e3",
                  "spring-b1-e2", "spring-i1-e3", "spring-a1-e3",
                  "tf-b1-e2", "tf-b1-e3", "tf-i1-e3", "tf-i2-e2", "tf-a1-e2", "tf-a1-e3"}
SPLIT = {"SK005": (14, 0, 4), "SK031": (0, 12, 6), "SK022": (7, 8, 3), "SK033": (0, 12, 6)}   # run, calculation, structure
VIDEOS = {"ts-b1": "zQnBQ4tB3ZA", "ts-b2": "hKkyCvu4MQ8", "ts-i1": "rewRQA9rBvs", "ts-i2": "EcCTIExsqmI",
          "ts-i3": "YpT0rCWdCaE", "ts-a1": "tD7DM99nH30", "k8s-b1": "VnvRFRk_51k", "k8s-b2": "qmDzcu5uY1I",
          "k8s-i1": "DsHHcA0kAAM", "k8s-i2": "T4Z7visMM4E", "k8s-i3": "xjpHggHKm78", "k8s-a1": "ADWQYCh0PJE",
          "spring-b1": "gJrjgg1KVL4", "spring-b2": "TBlB2_4_Sqo", "spring-i1": "6xKLH5QQQ_w", "spring-i2": "9nV70HXMg3A",
          "spring-i3": "GVeY08vUiPE", "spring-a1": "hLlGAQ5NfTE", "tf-b1": "HmxkYNv1ksg", "tf-b2": "l5k1ai_GBDE",
          "tf-i1": "RI0Ki5IRWKM", "tf-i2": "eQu3dHJNJa8", "tf-i3": "y5u0nixenuk", "tf-a1": "7hdyw5hoHOc"}
# One deliberately wrong answer per exercise, in the form the student sends it (option or line index, blank text, order).
WRONG = {"ts-b1-e1": 2, "ts-b1-e2": 1, "ts-b1-e3": "size", "ts-b2-e1": 1, "ts-b2-e3": 3, "ts-i1-e1": 1, "ts-i1-e2": "==",
         "ts-i1-e3": 4, "ts-i2-e1": 1, "ts-i2-e2": "name", "ts-i3-e1": 1, "ts-i3-e2": 5, "ts-i3-e3": "async",
         "ts-a1-e1": 1, "ts-a1-e2": 2,
         "k8s-b1-e1": 1, "k8s-b1-e3": 0, "k8s-b2-e1": 5, "k8s-b2-e2": "create", "k8s-b2-e3": 1, "k8s-i1-e1": 3, "k8s-i1-e2": 4,
         "k8s-i2-e1": 1, "k8s-i2-e2": "80", "k8s-i2-e3": 9, "k8s-i3-e1": 1, "k8s-i3-e2": 1, "k8s-i3-e3": 3,
         "k8s-a1-e1": 1, "k8s-a1-e2": 0,
         "spring-b1-e1": 2, "spring-b1-e2": 0, "spring-b1-e3": 1, "spring-b2-e1": 1, "spring-b2-e2": "notifier",
         "spring-b2-e3": 1, "spring-i1-e1": 1, "spring-i1-e2": 11, "spring-i2-e1": 1, "spring-i2-e2": "get",
         "spring-i2-e3": 5, "spring-i3-e1": 1, "spring-i3-e2": "GreaterThan", "spring-i3-e3": 1, "spring-a1-e1": 1,
         "spring-a1-e2": 4, "spring-a1-e3": 1,
         "tf-b1-e1": 1, "tf-b1-e3": 0, "tf-b2-e1": 1, "tf-b2-e2": "aws_s3_bucket", "tf-b2-e3": 0, "tf-i1-e1": 1,
         "tf-i1-e2": "name", "tf-i1-e3": 1, "tf-i2-e1": 1, "tf-i2-e3": 1, "tf-i3-e1": 1, "tf-i3-e2": "1", "tf-i3-e3": 2,
         "tf-a1-e1": 2, "tf-a1-e3": 0}
SWAPPED = {"ts-b2-e2": (1, 2), "ts-i2-e3": (1, 2), "ts-a1-e3": (0, 1), "k8s-b1-e2": (1, 2), "k8s-i1-e3": (3, 4),
           "k8s-a1-e3": (2, 3), "spring-i1-e3": (2, 3), "tf-b1-e2": (1, 2), "tf-i2-e2": (0, 1),
           "tf-a1-e2": (2, 3)}                          # order_steps: these two lines swapped is the wrong answer


def wrong_answer(ex):
    if ex["type"] == "order_steps":
        lines = list(ex["lines"])
        i, j = SWAPPED[ex["id"]]
        lines[i], lines[j] = lines[j], lines[i]
        return lines
    return WRONG[ex["id"]]


def key(ex):
    if ex["type"] in ("predict_output", "find_bug"):
        return ex["answer"]
    return ex["answers"][0] if ex["type"] == "fill_blank" else list(ex["lines"])


def as_key(ex, answer):
    """The exercise with the given answer used as its key, for the runner (run exercises)."""
    if ex["type"] == "predict_output":
        return dict(ex, answer=answer)
    if ex["type"] == "fill_blank":
        return dict(ex, answers=[answer])
    if ex["type"] == "find_bug":
        return dict(ex, answer=answer)
    return dict(ex, lines=answer)


def marked(ex):
    return ex["options"][ex["answer"]]


def marked_question(qid):
    q = QUESTIONS[qid]
    return q["options"][q["answer"]]


class Batch5Split(unittest.TestCase):
    def test_every_exercise_has_one_proof_method_and_the_split_matches(self):
        self.assertEqual(len(EXERCISES), 72)
        self.assertEqual(RUN | CALCULATION | STRUCTURE_ONLY, set(EXERCISES))
        self.assertFalse(RUN & CALCULATION or RUN & STRUCTURE_ONLY or CALCULATION & STRUCTURE_ONLY)
        self.assertEqual({e for e in EXERCISES if EXERCISES[e]["language"] in curriculum.RUNNABLE_LANGUAGES}, RUN)
        for sid, (run, calc, structure) in SPLIT.items():
            ids = {e["id"] for t in BANK[sid] for e in t["exercises"]}
            self.assertEqual((len(ids & RUN), len(ids & CALCULATION), len(ids & STRUCTURE_ONLY)), (run, calc, structure), sid)
        self.assertEqual(set(CHECKS), CALCULATION)                     # every calculation exercise has a model check
        self.assertEqual(set(WRONG) | set(SWAPPED), set(EXERCISES))   # and every exercise a wrong answer

    def test_videos_are_the_approved_ones_and_marked_author_must_watch(self):
        self.assertEqual({tid: t["video"]["youtube_id"] for tid, t in TOPICS.items()}, VIDEOS)
        for t in TOPICS.values():
            video = t["video"]
            self.assertIs(video.get("author_must_watch"), True, t["id"])
            self.assertNotIn("minutes", video, t["id"])                 # no length until the author has watched it
            self.assertEqual(video["checked_on"], "2026-12-03", t["id"])
        others = {t["video"]["youtube_id"] for sid, ts in BANK.items() if sid not in BATCH5 for t in ts}
        self.assertFalse(set(VIDEOS.values()) & others)                 # no video is reused from another lesson

    def test_typescript_exercises_have_no_setup_and_the_harness_only_removes_types(self):
        for e in EXERCISES.values():
            if e["language"] == "typescript":
                self.assertNotIn("setup", e, e["id"])                   # the whole program is the student's code
        self.assertIn("loader: 'ts'", TS_HARNESS)
        self.assertNotEqual(TS_HARNESS, JSX_HARNESS)

    def test_spring_boot_runs_plain_java_only(self):
        """The run Spring Boot exercises never use Spring: no Spring import or annotation is compiled."""
        for e in EXERCISES.values():
            if e["language"] == "java":
                text = "\n".join([e.get("setup", ""), e.get("code", ""), "\n".join(e.get("lines", [])), e.get("fix", "")])
                self.assertNotIn("springframework", text, e["id"])
                self.assertFalse(re.search(r"@(RestController|Service|Component|Repository|Autowired|Value|Valid)\b",
                                           text), e["id"])
                self.assertNotIn("System.out", e.get("setup", ""), e["id"])       # setups hold classes, not the output
        self.assertNotIn("springframework", TOPICS["spring-b2"]["example"]["code"])   # the one example that is run


# ---------------------------------------------------------------------------------------------- TypeScript (run)
@needs_ts
class TypeScriptProofs(unittest.TestCase):
    def test_worked_examples_print_what_their_comments_say(self):
        tids = [t["id"] for t in BANK["SK005"]]
        programs, expected = [], []
        for tid in tids:
            code, shown = trailing_comments(TOPICS[tid]["example"]["code"], "// ")
            self.assertEqual(TOPICS[tid]["example"]["language"], "typescript")
            self.assertTrue(shown, tid)
            programs.append(code)
            expected.append(shown)
        for tid, got, shown in zip(tids, run_typescript(programs), expected):
            self.assertEqual(got.splitlines(), shown, tid)

    def test_quiz_answers_with_a_fixed_output(self):
        examples = {t: trailing_comments(TOPICS[t]["example"]["code"], "// ")[0] for t in ("ts-b2", "ts-i1", "ts-i3")}
        runs = run_typescript([
            examples["ts-b2"],
            examples["ts-i1"],
            examples["ts-i3"],
            "async function count(): Promise<number> { return 3; }\nconsole.log(count() instanceof Promise);",   # ts-i3-q3
            "async function f(): Promise<number> { return 200; }\nconsole.log(typeof f());",                       # ts-i3-d1
        ])
        self.assertEqual(runs[0].splitlines()[1], marked_question("ts-b2-q1"))           # undefined
        self.assertEqual(runs[1].split()[3], marked_question("ts-i1-q2"))                # 00042
        self.assertEqual(runs[2].split()[0], marked_question("ts-i3-q2"))                # 1 product kept
        self.assertEqual(runs[3], "true")
        self.assertTrue(marked_question("ts-i3-q3").startswith("A promise"))
        self.assertEqual(runs[4], "object")                                              # a Promise object
        self.assertEqual(marked_question("ts-i3-d1"), "A promise")

    def test_types_are_removed_not_checked(self):
        """The documented limitation: a program tsc would reject (a string in a number) still runs here."""
        runs = run_typescript(["const qty: number = \"three\" as any;\nconsole.log(qty, typeof qty);",
                               "let rooms = 4;\n// @ts-ignore\nrooms = \"five\";\nconsole.log(rooms);",
                               "const n: number = \"three\";\nconsole.log(typeof n);",
                               "let x: = 1;"])
        self.assertEqual(runs[:3], ["three string", "five", "string"])     # type errors are NOT caught by the runner
        self.assertEqual(runs[3], "SyntaxError")                           # only code that cannot be parsed fails
        self.assertTrue(marked_question("ts-b1-q1").startswith("They are removed"))


# ---------------------------------------------------------------------------------------------- Kubernetes (calculation)
KIND_API = {"Pod": "v1", "Service": "v1", "ConfigMap": "v1", "Secret": "v1", "Deployment": "apps/v1",
            "HorizontalPodAutoscaler": "autoscaling/v2"}       # the documented API group of each kind used in the lessons
NODE_PORTS = range(30000, 32768)                               # the default NodePort range, 30000-32767


def manifest_problems(doc):
    """Fields of a manifest that a cluster would refuse, in this small model: the four top-level fields and the
    apiVersion of the kind."""
    problems = [f for f in ("apiVersion", "kind", "metadata", "spec") if f not in doc]
    if doc.get("kind") in KIND_API and doc.get("apiVersion") != KIND_API[doc["kind"]]:
        problems.append("apiVersion")
    return problems


def cpu_millicores(text):
    text = str(text)
    return int(text[:-1]) if text.endswith("m") else int(float(text) * 1000)


def memory_mi(text):
    number, unit = re.fullmatch(r"(\d+)(Mi|Gi)", str(text)).groups()
    return int(number) * (1024 if unit == "Gi" else 1)


def rolling_limits(replicas, surge, unavailable):
    """(most Pods, fewest available Pods): a percentage of replicas, maxSurge rounded up, maxUnavailable rounded down."""
    pods = lambda value, rounding: rounding(replicas * int(str(value).rstrip("%")) / 100) if str(value).endswith("%") \
        else int(value)
    return replicas + pods(surge, math.ceil), replicas - pods(unavailable, math.floor)


def labels(text):
    return dict(part.split("=") for part in text.split(","))


def selects(selector, pod_labels):
    """A Pod matches when it has every selector label with the same value; extra labels do not matter."""
    return all(pod_labels.get(k) == v for k, v in selector.items())


def pods_that_fit(free_cpu, free_mem, cpu, mem):
    return min(cpu_millicores(free_cpu) // cpu_millicores(cpu), memory_mi(free_mem) // memory_mi(mem))


def limits_below_requests(resources):
    req, lim = resources["requests"], resources["limits"]
    convert = {"cpu": cpu_millicores, "memory": memory_mi}
    return [name for name in lim if name in req and convert[name](lim[name]) < convert[name](req[name])]


def hpa_replicas(current, utilization, target, low, high):
    """The documented HPA rule: ceil(current x utilization / target), kept between min and max (tolerance and
    stabilization windows are left out: the lesson's numbers are far outside the 10% tolerance)."""
    return max(low, min(high, math.ceil(current * utilization / target)))


def line_of(lines, text, after=0):
    return next(i for i, line in enumerate(lines) if i >= after and line.strip().startswith(text))


def option_check(compute):
    """A check for a predict_output exercise: the chosen option must equal what the model computes."""
    return lambda ex, answer: ex["options"][answer] == compute(ex)


def check_b1_e1(ex):
    desired, running, lost = map(int, re.findall(r"\d+", re.sub(r"worker-\d+", "", ex["code"])))
    return str(max(desired - (running - lost), 0))


def check_b2_e1(ex, answer):
    doc = parse_yaml("\n".join(ex["lines"]))
    blamed = {line_of(ex["lines"], f"{field}:") for field in manifest_problems(doc)}
    fixed = list(ex["lines"])
    fixed[ex["answer"]] = ex["fix"]
    return answer in blamed and manifest_problems(parse_yaml("\n".join(fixed))) == []


def ready_pods(table):
    rows = [line.split() for line in table.splitlines()[1:]]
    return sum(1 for row in rows if row[1].split("/")[0] == row[1].split("/")[1])


def check_i1_e1(ex):
    spec = parse_yaml(ex["code"])
    most, fewest = rolling_limits(int(spec["replicas"]), spec["maxSurge"], spec["maxUnavailable"])
    return f"at most {most}, at least {fewest}"


def check_i1_e2(ex, answer):
    spec = parse_yaml("\n".join(ex["lines"]))["spec"]
    wanted, template = spec["selector"]["matchLabels"], spec["template"]["metadata"]["labels"]
    start = line_of(ex["lines"], "template:")
    blamed = {line_of(ex["lines"], f"{k}:", start) for k, v in wanted.items() if template.get(k) != v}
    fixed = list(ex["lines"])
    fixed[ex["answer"]] = ex["fix"]
    spec = parse_yaml("\n".join(fixed))["spec"]
    return answer in blamed and selects(spec["selector"]["matchLabels"], spec["template"]["metadata"]["labels"])


def check_i2_e1(ex):
    head, pods = ex["code"].split("\n\n")
    selector = labels(head.split(": ", 1)[1])
    return str(sum(selects(selector, labels(line.split()[1])) for line in pods.splitlines()))


def check_i2_e2(ex, answer):
    pod, service = ex["code"].replace("____", answer).split("\n---\n")
    container_port = parse_yaml(pod)["containers"][0]["ports"][0]["containerPort"]
    return parse_yaml(service)["spec"]["ports"][0]["targetPort"] == container_port


def check_i2_e3(ex, answer):
    ports = lambda lines: parse_yaml("\n".join(lines))["spec"]["ports"][0]
    blamed = {line_of(ex["lines"], "nodePort:")} if int(ports(ex["lines"])["nodePort"]) not in NODE_PORTS else set()
    fixed = list(ex["lines"])
    fixed[ex["answer"]] = ex["fix"]
    return answer in blamed and int(ports(fixed)["nodePort"]) in NODE_PORTS


def check_i3_e1(ex):
    cpu, mem, req_cpu, req_mem = re.findall(r"(\d+m|\d+Gi|\d+Mi) (?:CPU|memory)", ex["code"])
    return str(pods_that_fit(cpu, mem, req_cpu, req_mem))


def check_i3_e2(ex):
    return base64.b64decode(parse_yaml(ex["code"])["data"]["password"]).decode()


def check_i3_e3(ex, answer):
    resources = parse_yaml("\n".join(ex["lines"]))["resources"]
    start = line_of(ex["lines"], "limits:")
    blamed = {line_of(ex["lines"], f"{name}:", start) for name in limits_below_requests(resources)}
    fixed = list(ex["lines"])
    fixed[ex["answer"]] = ex["fix"]
    return answer in blamed and limits_below_requests(parse_yaml("\n".join(fixed))["resources"]) == []


def check_a1_e1(ex):
    s = {k: int(v) for k, v in parse_yaml(ex["code"]).items()}
    return str(hpa_replicas(s["currentReplicas"], s["currentCPUUtilization"], s["targetCPUUtilization"],
                            s["minReplicas"], s["maxReplicas"]))


# Every calculation exercise: a check that takes the student's answer and decides with the model.
CHECKS = {"k8s-b1-e1": option_check(check_b1_e1), "k8s-b2-e1": check_b2_e1,
          "k8s-b2-e3": option_check(lambda ex: str(ready_pods(ex["code"]))),
          "k8s-i1-e1": option_check(check_i1_e1), "k8s-i1-e2": check_i1_e2, "k8s-i2-e1": option_check(check_i2_e1),
          "k8s-i2-e2": check_i2_e2, "k8s-i2-e3": check_i2_e3, "k8s-i3-e1": option_check(check_i3_e1),
          "k8s-i3-e2": option_check(check_i3_e2), "k8s-i3-e3": check_i3_e3, "k8s-a1-e1": option_check(check_a1_e1)}


class KubernetesProofs(unittest.TestCase):
    def test_every_calculation_exercise_is_proven_by_its_model(self):
        for eid in sorted(e for e in CALCULATION if e.startswith("k8s-")):
            with self.subTest(exercise=eid):
                self.assertTrue(CHECKS[eid](EXERCISES[eid], key(EXERCISES[eid])))

    def test_desired_state_and_ready_pods(self):
        code = TOPICS["k8s-b1"]["example"]["code"]
        desired = int(re.search(r"desired: (\d+)", code).group(1))
        running = [int(n) for n in re.findall(r"running (\d+)", code)]
        self.assertEqual(desired - running[1], int(re.search(r"creates (\d+) Pods", code).group(1)))
        self.assertEqual(running[2], desired)
        self.assertEqual(marked_question("k8s-b1-q1"), str(5 - 2))
        yaml_part, commands = TOPICS["k8s-b2"]["example"]["code"].split("\n\n")
        pod = parse_yaml(yaml_part)
        self.assertEqual(manifest_problems(pod), [])
        self.assertEqual(pod["spec"]["containers"][0]["ports"][0]["containerPort"], "80")
        self.assertEqual(ready_pods("\n".join(commands.splitlines()[3:])), 1)       # hello 1/1
        self.assertEqual(marked_question("k8s-b2-q1"), KIND_API["Deployment"])
        self.assertEqual(manifest_problems({"apiVersion": "v1", "kind": "Deployment", "metadata": {}, "spec": {}}),
                         ["apiVersion"])

    def test_rolling_updates_and_selectors(self):
        yaml_part, note = TOPICS["k8s-i1"]["example"]["code"].split("\n\n")
        spec = parse_yaml(yaml_part)["spec"]
        rolling = spec["strategy"]["rollingUpdate"]
        most, fewest = rolling_limits(int(spec["replicas"]), rolling["maxSurge"], rolling["maxUnavailable"])
        self.assertIn(f"at most 4 + 1 = {most} Pods", note)
        self.assertIn(f"at least 4 - 1 = {fewest} are available", note)
        self.assertTrue(selects(spec["selector"]["matchLabels"], spec["template"]["metadata"]["labels"]))
        self.assertEqual(marked_question("k8s-i1-q1"), str(rolling_limits(4, "25%", "25%")[0]))
        self.assertEqual(rolling_limits(6, "50%", 0), (9, 6))                        # the challenge's numbers

    def test_services(self):
        yaml_part, pods = TOPICS["k8s-i2"]["example"]["code"].split("\n\n")
        service = parse_yaml(yaml_part)["spec"]
        chosen = []
        for line in pods.splitlines():
            name, pod_labels, _, result = line.split(maxsplit=3)
            self.assertEqual(selects(service["selector"], labels(pod_labels)), result == "receives traffic", name)
            chosen += [name] if result == "receives traffic" else []
        self.assertEqual(str(len(chosen)), marked_question("k8s-i2-q1"))
        self.assertEqual(marked_question("k8s-i2-q2"), service["ports"][0]["targetPort"])
        self.assertNotIn(8081, NODE_PORTS)
        self.assertIn(30081, NODE_PORTS)

    def test_resources_probes_and_secrets(self):
        yaml_part, notes = TOPICS["k8s-i3"]["example"]["code"].split("\n\n")
        container = parse_yaml(yaml_part)["containers"][0]
        req = container["resources"]["requests"]
        fit = pods_that_fit("2000m", "4Gi", req["cpu"], req["memory"])
        self.assertIn(f"min(2000 / {cpu_millicores(req['cpu'])}, 4096 / {memory_mi(req['memory'])}) = {fit}", notes)
        self.assertEqual(limits_below_requests(container["resources"]), [])
        probe = container["livenessProbe"]
        seconds = int(probe["failureThreshold"]) * int(probe["periodSeconds"])
        self.assertIn(f"= {seconds} s", notes)
        self.assertEqual(marked_question("k8s-i3-q2"), f"{seconds} seconds")
        self.assertEqual(cpu_millicores("500m") / 1000, 0.5)
        self.assertEqual(marked_question("k8s-i3-q1"), "Half a core")
        self.assertEqual(container["env"][0]["valueFrom"]["secretKeyRef"], {"name": "db", "key": "password"})

    def test_autoscaler(self):
        yaml_part, decisions = TOPICS["k8s-a1"]["example"]["code"].split("\n\n")
        spec = parse_yaml(yaml_part)["spec"]
        target = int(spec["metrics"][0]["resource"]["target"]["averageUtilization"])
        low, high = int(spec["minReplicas"]), int(spec["maxReplicas"])
        for current, utilization, shown in re.findall(r"(\d+) Pods at (\d+)% .* = (\d+) Pods", decisions):
            self.assertEqual(hpa_replicas(int(current), int(utilization), target, low, high), int(shown))
        self.assertEqual(marked_question("k8s-a1-q1"), str(hpa_replicas(5, 100, 50, 2, 8)))
        self.assertEqual(spec["scaleTargetRef"]["kind"], "Deployment")


# ---------------------------------------------------------------------------------------------- Spring Boot
def join_names(names):
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def scanned(base, cls):
    """Component scanning (documented): the application class's package and its sub-packages, nothing else."""
    package = cls.rsplit(".", 1)[0]
    return package == base or package.startswith(base + ".")


def check_spring_b1_e1(ex):
    head, classes = ex["code"].split("\n\n")
    base = re.search(r"on ([\w.]+)\.\w+$", head).group(1)
    return join_names(c.rsplit(".", 1)[1] for c in classes.splitlines() if scanned(base, c))


def auto_configured(ex):
    """Conditional auto-configuration (documented): it applies when its library is on the classpath AND you have not
    defined a bean of that type yourself."""
    head, table = ex["code"].split("\n\n")
    classpath = {x.strip() for x in re.search(r"classpath: (.*)", head).group(1).split(",")}
    yours = {x.strip() for x in re.search(r"your beans: (.*)", head).group(1).split(",")}
    rows = [re.split(r"\s{2,}", line.strip()) for line in table.splitlines()[1:]]
    return [name for name, needs, bean in rows if needs in classpath and bean not in yours]


def bean_cycle(ex):
    """Constructor injection as a graph: a cycle means no bean of it can be created first (graphlib finds it)."""
    graph = {}
    for line in ex["code"].splitlines():
        bean, params = re.fullmatch(r"(\w+)\((.*)\)", line).groups()
        graph[bean] = [p.split()[0] for p in params.split(",") if p.strip()]
    try:
        TopologicalSorter(graph).prepare()
        return None
    except CycleError as exc:
        return set(exc.args[1])


def check_spring_b2_e3(ex, answer):
    cycle, option = bean_cycle(ex), ex["options"][answer]
    if cycle is None:
        return option.startswith("All")
    return "cycle" in option and set(re.findall(r"\b[A-Z]\w*Service\b", option)) == cycle


def route(base, mappings, method, path):
    """Request mapping (documented): a path template segment {x} matches one segment; a matching path with another
    method gives 405, no matching path gives 404."""
    segments = path.strip("/").split("/")
    found = []
    for verb, sub, handler in mappings:
        template = (base + sub).strip("/").split("/")
        if len(template) == len(segments) and all(t == s or (t.startswith("{") and t.endswith("}"))
                                                  for t, s in zip(template, segments)):
            values = [s for t, s in zip(template, segments) if t.startswith("{")]
            found.append((verb, handler, values))
    for verb, handler, values in found:
        if verb == method:
            return handler + (f" with id = {values[0]}" if values else "")
    return "405 Method Not Allowed" if found else "404 Not Found"


def mappings_of(text):
    base = re.search(r"@RequestMapping\(\"([^\"]*)\"\)", text).group(1)
    found = re.findall(r"@(Get|Post|Put|Delete)Mapping(?:\(\"([^\"]*)\"\))?\s+->\s+(\S+)", text)
    return base, [(verb.upper(), sub, handler) for verb, sub, handler in found]


def check_spring_i1_e1(ex):
    base, mappings = mappings_of(ex["code"])
    method, path = re.search(r"request: (\w+) (\S+)", ex["code"]).groups()
    return route(base, mappings, method, path)


def env_name(key):
    """Relaxed binding (documented): upper case, dots become underscores, dashes are removed."""
    return key.upper().replace(".", "_").replace("-", "")


def effective(key, base, profile, environment, command_line, default=None):
    """Property precedence (documented, the everyday part), lowest to highest: @Value default, application.properties,
    the active profile's file, environment variables, command-line arguments."""
    value = default
    for source in (base, profile, {k: v for k, v in environment.items()}, command_line):
        for k, v in source.items():
            if k == key or (source is not base and source is not profile and k == env_name(key)):
                value = v
    return value


def check_spring_i2_e1(ex):
    rows = dict(re.split(r":\s+", line, maxsplit=1) for line in ex["code"].splitlines())
    pair = lambda text: dict([text.split("=", 1)]) if "=" in text else {}
    profile = rows["active profile"]
    return effective("server.port", pair(rows["application.properties"]), pair(rows[f"application-{profile}.properties"]),
                     pair(rows["environment"]), pair(rows["command line"]))


PLACEHOLDER = re.compile(r"\$\{([^}:]+)(?::([^}]*))?\}")


def unresolved(lines):
    """@Value placeholders (documented): ${key} needs the key; ${key:default} falls back to the default."""
    start, end = lines.index("# application.properties"), next(i for i, x in enumerate(lines) if x.endswith(".java"))
    props = dict(x.split("=", 1) for x in lines[start + 1:end])
    return [i for i, x in enumerate(lines) for key, default in PLACEHOLDER.findall(x)
            if key not in props and not PLACEHOLDER.search(x).group(0).count(":")]


def check_spring_i2_e3(ex, answer):
    fixed = list(ex["lines"])
    fixed[ex["answer"]] = ex["fix"]
    return answer in unresolved(ex["lines"]) and unresolved(fixed) == []


DERIVED_OPS = {"LessThan": "<", "GreaterThan": ">", "": "="}


def derived_sql(method):
    """Spring Data's documented naming rules, the part the lessons use: findBy, criteria joined by And, the keywords
    LessThan / GreaterThan (else equality) and OrderBy<Property>Asc|Desc. Raises ValueError for anything else."""
    found = re.fullmatch(r"findBy(\w+?)(?:OrderBy([A-Z]\w*?)(Asc|Desc))?", method)
    if not found:
        raise ValueError(method)
    criteria, order, direction = found.groups()
    where = []
    for part in criteria.split("And"):
        prop, op = re.fullmatch(r"([A-Z][a-z]+)(LessThan|GreaterThan|)", part).groups()
        where.append(f"{prop.lower()} {DERIVED_OPS[op]} ?")
    sql = "SELECT * FROM product WHERE " + " AND ".join(where)
    return sql + (f" ORDER BY {order.lower()} {direction.upper()}" if order else "")


def product_db(table):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE product (id INTEGER, name TEXT, category TEXT, price INTEGER)")
    for line in table.splitlines()[1:]:
        pid, name, category, price = line.split()
        db.execute("INSERT INTO product VALUES (?, ?, ?, ?)", (int(pid), name, category, int(price)))
    return db


def run_derived(table, method, args):
    db = product_db(table)
    try:
        return [row[1] for row in db.execute(derived_sql(method), args).fetchall()]
    finally:
        db.close()


def i3_table():
    return EXERCISES["spring-i3-e1"]["code"].split("\n\n")[0].split("\n", 1)[1]


def check_spring_i3_e1(ex):
    call = ex["code"].split("\n\n")[1]
    method, raw = re.search(r"\.(\w+)\((.*)\)", call).groups()
    args = [json.loads(a.strip()) for a in raw.split(",")]
    return ", ".join(run_derived(i3_table(), method, args))


def check_spring_i3_e2(ex, answer):
    method = re.search(r"(findBy\w*____\w*)\(", ex["code"]).group(1).replace("____", answer)
    try:
        got = run_derived(i3_table(), method, [1000])
    except (ValueError, AttributeError):
        return False
    db = product_db(i3_table())
    try:
        wanted = [row[0] for row in db.execute("SELECT name FROM product WHERE price < 1000").fetchall()]
    finally:
        db.close()
    return got == wanted


# ---------------------------------------------------------------------------------------------- Terraform
def plan_summary(text):
    """Plan symbols (documented): + create, ~ update in place, - destroy, -/+ and +/- replace (one add and one destroy)."""
    add = change = destroy = 0
    for line in text.splitlines():
        symbol = line.split()[0] if line.strip() else ""
        add += symbol in ("+", "-/+", "+/-")
        change += symbol == "~"
        destroy += symbol in ("-", "-/+", "+/-")
    return f"Plan: {add} to add, {change} to change, {destroy} to destroy."


RESOURCE = re.compile(r"resource \"(\w+)\" \"(\w+)\" \{(.*?)\n\}", re.S)
REFERENCE = re.compile(r"\b(aws_\w+\.\w+)\.\w+")


def resources(text):
    """{address: [addresses it refers to]} for the resource blocks in the fixed text (references only; nothing else of
    HCL is read or evaluated)."""
    return {f"{t}.{n}": sorted(set(REFERENCE.findall(body))) for t, n, body in RESOURCE.findall(text)}


def check_tf_b2_e1(ex, answer):
    rounds = job_rounds(resources(ex["code"]))
    groups = ex["options"][answer].split(", then ")
    if not groups[0].endswith(" first (together)"):
        return False
    parsed = [set(groups[0].replace(" first (together)", "").split(" and "))] + [{g} for g in groups[1:]]
    return parsed == [set(r) for r in rounds]


def check_tf_b2_e2(ex, answer):
    blocks = resources(ex["code"].replace("____", answer))
    own = "aws_s3_bucket_versioning.reports"
    return answer in blocks and answer != own and blocks[own] == [answer]


def undeclared(lines):
    declared = set(resources("\n".join(lines)))
    return [i for i, line in enumerate(lines) for ref in REFERENCE.findall(line) if ref not in declared]


def check_fix_repairs(ex, answer, problems):
    fixed = list(ex["lines"])
    fixed[ex["answer"]] = ex["fix"]
    return answer in problems(ex["lines"]) and problems(fixed) == []


def variable_value(default, env=None, tfvars=None, auto_tfvars=None, command_line=None):
    """Variable precedence (documented), lowest to highest: default, TF_VAR_ environment variable, terraform.tfvars,
    *.auto.tfvars, -var-file / -var on the command line."""
    value = default
    for source in (env, tfvars, auto_tfvars, command_line):
        if source is not None:
            value = source
    return value


def check_tf_i1_e1(ex):
    code = ex["code"]
    default = re.search(r"default = \"([^\"]+)\"", code).group(1)
    env = re.search(r"TF_VAR_\w+=(\S+)", code)
    tfvars = re.search(r"terraform\.tfvars: \w+ = \"([^\"]+)\"", code)
    cli = re.search(r"-var=\"\w+=([^\"]+)\"", code)
    return variable_value(default, env and env.group(1), tfvars and tfvars.group(1), None, cli and cli.group(1))


def declared_locals(text):
    block = re.search(r"locals \{(.*?)\n\}", text, re.S).group(1)
    return set(re.findall(r"^\s+(\w+)\s*=", block, re.M))


def drift_plan(code_value, real_value, attribute):
    """Plan makes reality match the code: a different real value is updated back in place (for this attribute)."""
    return "No changes" if code_value == real_value else f"~ update in-place: {attribute} {real_value} -> {code_value}"


def check_tf_i2_e1(ex):
    code = re.search(r"instance_type = \"([^\"]+)\"\n\}", ex["code"]).group(1)
    real = re.search(r"real:\s+instance_type = \"([^\"]+)\"", ex["code"]).group(1)
    return drift_plan(code, real, "instance_type")


def state_plan(state, config):
    """In the configuration but not in the state: create; in the state but not in the configuration: destroy."""
    add, destroy = len(set(config) - set(state)), len(set(state) - set(config))
    return "No changes." if not add and not destroy else f"Plan: {add} to add, 0 to change, {destroy} to destroy."


def check_tf_i2_e3(ex):
    state_part, config_part = ex["code"].split("\n\n")
    return state_plan(state_part.splitlines()[1:], [line.split()[0] for line in config_part.splitlines()[1:]])


def count_plan(old, new, address="aws_instance.app"):
    """count addresses are positions: a different name at a position changes it; a missing position is destroyed."""
    parts = [f"{address}[{i}] changes {old[i]} -> {new[i]}" for i in range(len(new)) if old[i] != new[i]]
    parts += [f"{address}[{i}] is destroyed" for i in range(len(new), len(old))]
    return " and ".join(parts) or "Nothing changes"


def check_tf_i3_e1(ex):
    old, new = (json.loads(x) for x in re.search(r"was (\[.*?\]) and is now (\[.*?\])", ex["code"]).groups())
    return count_plan(old, new)


def check_tf_i3_e2(ex, answer):
    keys = json.loads(re.search(r"toset\((\[.*?\])\)", ex["code"]).group(1))
    quoted = len(answer) >= 2 and answer[0] == answer[-1] and answer[0] in "\"'"
    return quoted and answer[1:-1] == "worker" and answer[1:-1] in keys


def unknown_module_outputs(lines):
    outputs = {m for line in lines for m in re.findall(r"^output \"(\w+)\"", line)}
    return [i for i, line in enumerate(lines) for _, out in re.findall(r"module\.(\w+)\.(\w+)", line)
            if out not in outputs]


def version_tuple(text):
    return tuple(int(x) for x in text.split("."))


def pessimistic(constraint, version):
    """~> (documented): at least the given version; only the right-most given part may grow, so ~> 5.31 is
    >= 5.31, < 6.0 and ~> 5.31.0 is >= 5.31.0, < 5.32.0."""
    low = version_tuple(constraint)
    high = low[:-2] + (low[-2] + 1,)
    v = version_tuple(version)
    return low <= v[:len(low)] + (0,) * (len(low) - len(v)) and v[:len(high)] < high


def check_tf_a1_e1(ex):
    constraint = re.search(r"version = \"~> ([\d.]+)\"", ex["code"]).group(1)
    available = [v.strip() for v in re.search(r"available: (.*)", ex["code"]).group(1).split(",")]
    allowed = [v for v in available if pessimistic(constraint, v)]
    return f"Only {allowed[0]}" if len(allowed) == 1 else "All four" if len(allowed) == 4 else join_names(allowed)


CHECKS.update({
    "spring-b1-e1": option_check(check_spring_b1_e1),
    "spring-b1-e3": option_check(lambda ex: join_names(auto_configured(ex))),
    "spring-b2-e3": check_spring_b2_e3, "spring-i1-e1": option_check(check_spring_i1_e1),
    "spring-i2-e1": option_check(check_spring_i2_e1), "spring-i2-e3": check_spring_i2_e3,
    "spring-i3-e1": option_check(check_spring_i3_e1), "spring-i3-e2": check_spring_i3_e2,
    "tf-b1-e1": option_check(lambda ex: plan_summary(ex["code"])), "tf-b2-e1": check_tf_b2_e1,
    "tf-b2-e2": check_tf_b2_e2, "tf-b2-e3": lambda ex, answer: check_fix_repairs(ex, answer, undeclared),
    "tf-i1-e1": option_check(check_tf_i1_e1),
    "tf-i1-e2": lambda ex, answer: answer in declared_locals(ex["code"]),
    "tf-i2-e1": option_check(check_tf_i2_e1), "tf-i2-e3": option_check(check_tf_i2_e3),
    "tf-i3-e1": option_check(check_tf_i3_e1), "tf-i3-e2": check_tf_i3_e2,
    "tf-i3-e3": lambda ex, answer: check_fix_repairs(ex, answer, unknown_module_outputs),
    "tf-a1-e1": option_check(check_tf_a1_e1),
})


class SpringBootProofs(unittest.TestCase):
    """Spring itself is never run: these are models of its documented rules (calculation)."""

    def test_every_calculation_exercise_is_proven_by_its_model(self):
        for eid in sorted(e for e in CALCULATION if e.startswith(("spring-", "tf-"))):
            with self.subTest(exercise=eid):
                self.assertTrue(CHECKS[eid](EXERCISES[eid], key(EXERCISES[eid])))

    @needs_java
    def test_the_plain_java_worked_example_prints_what_its_comment_says(self):
        code, shown = trailing_comments(TOPICS["spring-b2"]["example"]["code"], "// ")
        self.assertEqual(run_java([code])[0].splitlines(), shown)
        self.assertEqual(shown, ["1200"])

    def test_scanning_auto_configuration_and_beans(self):
        self.assertEqual([o for o in QUESTIONS["spring-b1-q1"]["options"] if scanned("com.shop", o)],
                         [marked_question("spring-b1-q1")])
        self.assertFalse(scanned("com.shop", "com.shopping.Cart"))
        cycle = {"A": ["B"], "B": ["C"], "C": ["A"]}
        with self.assertRaises(CycleError):                                          # spring-b2-q2
            TopologicalSorter(cycle).prepare()
        self.assertTrue(marked_question("spring-b2-q2").startswith("Startup fails"))
        no_cycle = dict(EXERCISES["spring-b2-e3"], code="OrderService(PaymentService payments)\nPaymentService()")
        self.assertIsNone(bean_cycle(no_cycle))

    def test_routes_of_the_worked_example(self):
        code = TOPICS["spring-i1"]["example"]["code"]
        base = re.search(r"@RequestMapping\(\"([^\"]*)\"\)", code).group(1)
        mappings = [(v.upper(), sub, "handler") for v, sub in re.findall(r"@(Get|Post|Put|Delete)Mapping(?:\(\"([^\"]*)\"\))?",
                                                                          code)]
        self.assertEqual(route(base, mappings, "PUT", "/api/orders/7"), "405 Method Not Allowed")    # spring-i1-q2
        self.assertTrue(marked_question("spring-i1-q2").startswith("405"))
        self.assertIn("-> 405", next(line for line in code.splitlines() if "PUT" in line))
        self.assertEqual(route(base, mappings, "POST", "/api/orders"), "handler")
        self.assertEqual(route(base, mappings, "GET", "/api/products/7"), "404 Not Found")
        base, ex_mappings = mappings_of(EXERCISES["spring-i1-e1"]["code"])
        self.assertEqual(route(base, ex_mappings, "DELETE", "/api/orders/42"), "delete(id) with id = 42")

    def test_properties_of_the_worked_example(self):
        code = TOPICS["spring-i2"]["example"]["code"]
        sections, current = {}, None
        for line in code.split("\n\n")[0].splitlines():
            if line.startswith("// "):
                current = line[3:].split(" (")[0]
                sections[current] = {}
            else:
                k, v = line.split("=", 1)
                sections[current][k] = v
        values = {key: effective(key, sections["application.properties"], sections["application-prod.properties"],
                                 sections["environment"], {}, default)
                  for key, default in (("server.port", None), ("shop.currency", "USD"), ("shop.delivery-fee", "350"))}
        self.assertEqual(code.splitlines()[-1], f"// server.port = {values['server.port']}, currency = "
                                                f"{values['shop.currency']}, deliveryFee = {values['shop.delivery-fee']}")
        self.assertEqual(marked_question("spring-i2-q1"), values["server.port"])
        self.assertEqual(env_name("server.port"), marked_question("spring-i2-q3"))
        self.assertEqual(env_name("shop.delivery-fee"), "SHOP_DELIVERYFEE")
        self.assertEqual(effective("server.port", {"server.port": "8080"}, {}, {"SERVER_PORT": "9090"},
                                   {"server.port": "7000"}), "7000")                  # command line beats everything

    def test_derived_queries(self):
        code = TOPICS["spring-i3"]["example"]["code"]
        method = re.search(r"List<Product> (\w+)\(", code).group(1)
        self.assertEqual("// " + derived_sql(method), code.splitlines()[-1])
        self.assertEqual(derived_sql("findByPriceLessThan"), "SELECT * FROM product WHERE price < ?")   # spring-i3-q1
        self.assertTrue(marked_question("spring-i3-q1").startswith("Rows whose price is below"))
        with self.assertRaises(ValueError):
            derived_sql("searchByPrice")


class TerraformProofs(unittest.TestCase):
    """Terraform is never run and no HCL is evaluated: models of single documented rules on the fixed text."""

    def test_plans(self):
        plan, summary = TOPICS["tf-b1"]["example"]["code"].split("\n\n")
        self.assertEqual(plan_summary(plan), summary)
        self.assertEqual(plan_summary("-/+ resource \"aws_db_instance\" \"main\" {"), marked_question("tf-b1-q2"))
        code = TOPICS["tf-a1"]["example"]["code"].split("\n\n")[1]
        replace, summary = code.splitlines()[:2]
        self.assertTrue(replace.startswith("+/-"))                                   # create_before_destroy's symbol
        self.assertEqual(plan_summary(replace), summary)

    def test_references_and_order(self):
        code, order = TOPICS["tf-b2"]["example"]["code"].rsplit("\n\n", 1)
        rounds = job_rounds(resources(code))
        self.assertEqual(order, "Creation order: " + ", then ".join(r[0] for r in rounds))
        self.assertEqual(rounds[0], [marked_question("tf-b2-q2")])
        independent = job_rounds(resources("resource \"aws_s3_bucket\" \"a\" {\n}\nresource \"aws_s3_bucket\" \"b\" {\n}"))
        self.assertEqual(len(independent), 1)                                        # tf-b2-q3: at the same time
        self.assertTrue(marked_question("tf-b2-q3").startswith("At the same time"))

    def test_variables_and_locals(self):
        code = TOPICS["tf-i1"]["example"]["code"]
        sources = dict(line.split(": ", 1) for line in code.split("\n\n")[-1].splitlines()[:3])
        value = variable_value(sources["default"], sources["TF_VAR_env"], sources["terraform.tfvars"])
        self.assertEqual(value, marked_question("tf-i1-q1"))
        self.assertEqual(variable_value(sources["default"], sources["TF_VAR_env"], sources["terraform.tfvars"],
                                        command_line="qa"), marked_question("tf-i1-q2"))
        self.assertIn(f"var.env = {value}, output bucket_name = nova-{value}-logs", code)
        self.assertEqual(declared_locals(code), {"name_prefix"})
        self.assertEqual(variable_value("t3.micro", "t3.small", "t3.medium", "t3.xlarge"), "t3.xlarge")   # auto.tfvars

    def test_state(self):
        code = TOPICS["tf-i2"]["example"]["code"].split("\n\n")[1]
        attribute, code_value, real_value = re.search(r"(\w+)\s+code: (\S+)\s+state: \S+\s+real: (\S+)", code).groups()
        self.assertIn(drift_plan(code_value, real_value, attribute).replace("in-place:", "in-place,"), code)
        self.assertTrue(marked_question("tf-i2-q1").startswith(f"Change it back to {code_value}"))
        self.assertEqual(state_plan(["aws_instance.web"], ["aws_instance.web"]), "No changes.")   # with a moved block

    def test_count_for_each_and_versions(self):
        code = TOPICS["tf-i3"]["example"]["code"]
        old = json.loads(re.search(r"default = (\[.*?\])", code).group(1))
        new = [n for n in old if n != "worker"]
        self.assertIn("remove worker with count: " + count_plan(old, new, "app").replace(" and ", ", "), code)
        self.assertIn("remove worker with for_each: app[\"worker\"] is destroyed", code)
        self.assertEqual(len(set(old) - set(new)), int(marked_question("tf-i3-q2")))   # for_each: only the worker
        self.assertEqual(f"aws_instance.app[{3 - 1}]", marked_question("tf-i3-q1"))
        example = TOPICS["tf-a1"]["example"]["code"]
        allowed, refused = re.search(r"allows: (.*); not: (.*)", example).groups()
        self.assertTrue(all(pessimistic("5.31", v.strip()) for v in allowed.split(",")))
        self.assertFalse(any(pessimistic("5.31", v.strip()) for v in refused.split(",")))
        self.assertFalse(pessimistic("5.31", marked_question("tf-a1-q1")))
        self.assertTrue(pessimistic("5.31.0", "5.31.9") and not pessimistic("5.31.0", "5.32.0"))


# ---------------------------------------------------------------------------------------------- wrong answers
class WrongAnswersAreCaught(unittest.TestCase):
    """Every batch-5 exercise has a reference answer that passes and a deliberately wrong answer that is caught."""

    def test_the_grader_accepts_the_key_and_rejects_the_wrong_answer(self):
        for ex in EXERCISES.values():
            with self.subTest(exercise=ex["id"]):
                self.assertTrue(tutor.check_exercise(ex, key(ex))["correct"])
                self.assertFalse(tutor.check_exercise(ex, wrong_answer(ex))["correct"])

    def test_the_models_reject_the_wrong_answers_of_calculation_exercises(self):
        for eid in CALCULATION:
            with self.subTest(exercise=eid):
                self.assertFalse(CHECKS[eid](EXERCISES[eid], wrong_answer(EXERCISES[eid])))

    def test_the_runner_rejects_the_wrong_answers_of_run_exercises(self):
        for eid in sorted(RUN):
            with self.subTest(exercise=eid):
                ex = EXERCISES[eid]
                if missing_tool(ex["language"]):
                    self.skipTest(f"not verified: {missing_tool(ex['language'])} not installed")
                self.assertEqual(verify(ex), [])                                 # the reference answer passes
                self.assertNotEqual(verify(as_key(ex, wrong_answer(ex))), [])   # the wrong one is caught


if __name__ == "__main__":
    unittest.main()
