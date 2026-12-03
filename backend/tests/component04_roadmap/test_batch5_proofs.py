# Owner: Dewmi - Component 04.
"""Batch 5 (TypeScript, Kubernetes): proofs for every answer that can be computed, the run / calculation /
structure-only split, and a deliberately wrong answer for EVERY exercise that the check must catch.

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
- Wrong answers: run exercises - the runner must report a problem when the wrong answer is used as the key;
  calculation exercises - the model's check must reject it; structure-only exercises - only the server's grader
  (tutor.check_exercise) rejects it, which proves the grader compares with the key, NOT that the key is right.
No test uses the internet. Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
    .venv\\Scripts\\python -m unittest tests.component04_roadmap.test_batch5_proofs -v
"""
import base64
import math
import re
import unittest

from app.component04_roadmap import curriculum, tutor

from .exercise_runner import TS_HARNESS, JSX_HARNESS, missing_tool, run_typescript, verify
from .test_batch4_proofs import parse_yaml, trailing_comments

BANK = curriculum.load()
BATCH5 = {"SK005": "TypeScript", "SK031": "Kubernetes"}
TOPICS = {t["id"]: t for sid in BATCH5 for t in BANK[sid]}
EXERCISES = {e["id"]: e for t in TOPICS.values() for e in t["exercises"]}
QUESTIONS = {q["id"]: q for t in TOPICS.values() for q in t["quiz"] + t["diagnostic"]}
needs_ts = unittest.skipIf(missing_tool("typescript"), f"not verified: {missing_tool('typescript')} not installed")

# How each batch-5 exercise is proven (README, "Batch 5 verification").
RUN = {"ts-b1-e1", "ts-b1-e3", "ts-b2-e1", "ts-b2-e2", "ts-i1-e1", "ts-i1-e2", "ts-i1-e3", "ts-i2-e1", "ts-i2-e2",
       "ts-i2-e3", "ts-i3-e1", "ts-i3-e2", "ts-i3-e3", "ts-a1-e1"}
CALCULATION = {"k8s-b1-e1", "k8s-b2-e1", "k8s-b2-e3", "k8s-i1-e1", "k8s-i1-e2", "k8s-i2-e1", "k8s-i2-e2", "k8s-i2-e3",
               "k8s-i3-e1", "k8s-i3-e2", "k8s-i3-e3", "k8s-a1-e1"}
STRUCTURE_ONLY = {"ts-b1-e2", "ts-b2-e3", "ts-a1-e2", "ts-a1-e3",
                  "k8s-b1-e2", "k8s-b1-e3", "k8s-b2-e2", "k8s-i1-e3", "k8s-a1-e2", "k8s-a1-e3"}
SPLIT = {"SK005": (14, 0, 4), "SK031": (0, 12, 6)}     # run, calculation, structure only
VIDEOS = {"ts-b1": "zQnBQ4tB3ZA", "ts-b2": "hKkyCvu4MQ8", "ts-i1": "rewRQA9rBvs", "ts-i2": "EcCTIExsqmI",
          "ts-i3": "YpT0rCWdCaE", "ts-a1": "tD7DM99nH30", "k8s-b1": "VnvRFRk_51k", "k8s-b2": "qmDzcu5uY1I",
          "k8s-i1": "DsHHcA0kAAM", "k8s-i2": "T4Z7visMM4E", "k8s-i3": "xjpHggHKm78", "k8s-a1": "ADWQYCh0PJE"}
# One deliberately wrong answer per exercise, in the form the student sends it (option or line index, blank text, order).
WRONG = {"ts-b1-e1": 2, "ts-b1-e2": 1, "ts-b1-e3": "size", "ts-b2-e1": 1, "ts-b2-e3": 3, "ts-i1-e1": 1, "ts-i1-e2": "==",
         "ts-i1-e3": 4, "ts-i2-e1": 1, "ts-i2-e2": "name", "ts-i3-e1": 1, "ts-i3-e2": 5, "ts-i3-e3": "async",
         "ts-a1-e1": 1, "ts-a1-e2": 2,
         "k8s-b1-e1": 1, "k8s-b1-e3": 0, "k8s-b2-e1": 5, "k8s-b2-e2": "create", "k8s-b2-e3": 1, "k8s-i1-e1": 3, "k8s-i1-e2": 4,
         "k8s-i2-e1": 1, "k8s-i2-e2": "80", "k8s-i2-e3": 9, "k8s-i3-e1": 1, "k8s-i3-e2": 1, "k8s-i3-e3": 3,
         "k8s-a1-e1": 1, "k8s-a1-e2": 0}
SWAPPED = {"ts-b2-e2": (1, 2), "ts-i2-e3": (1, 2), "ts-a1-e3": (0, 1), "k8s-b1-e2": (1, 2), "k8s-i1-e3": (3, 4),
           "k8s-a1-e3": (2, 3)}                         # order_steps: these two lines swapped is the wrong answer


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
        self.assertEqual(len(EXERCISES), 36)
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
        for eid in CALCULATION:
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

    @needs_ts
    def test_the_runner_rejects_the_wrong_answers_of_run_exercises(self):
        for eid in sorted(RUN):
            with self.subTest(exercise=eid):
                ex = EXERCISES[eid]
                self.assertEqual(verify(ex), [])                                 # the reference answer passes
                self.assertNotEqual(verify(as_key(ex, wrong_answer(ex))), [])   # the wrong one is caught


if __name__ == "__main__":
    unittest.main()
