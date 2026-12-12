"""Profile generation latency under load (proposal Table 5: at most 5 seconds for the 95th percentile of requests).

Sends complete assessments (questionnaire + scenarios + four written answers) to POST /api/personality/assess on a
RUNNING backend, with 1, 5, 10 and 20 students submitting at the same time, and reports the response times.
Every request has different answers (questionnaire, choices and writing are drawn at random, and each answer
gets a unique tag, also across runs), so nothing is answered from the text model's in-memory embedding cache. No sign-in and no research consent are sent, so nothing
is saved.

Start a separate backend first, so the test does not disturb your own one, e.g. on port 8020:
    venv/Scripts/python.exe -m uvicorn app.main:app --port 8020
then
    venv/Scripts/python.exe -m app.component02_personality.calibration.load_test --url http://127.0.0.1:8020
Writes load_test.md next to this file.
"""
import argparse
import math
import os
import platform
import random
import statistics
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import httpx

from .. import psychometric, sjt

HERE = Path(__file__).parent
TARGET_SECONDS = 5.0
ENDPOINT = "/api/personality/assess"
# Sentences a student might write; each answer is a random selection of ~100 words, so every request differs.
SENTENCES = [
    "I usually start by reading the brief carefully and writing down what the final result should look like.",
    "When I get stuck I break the problem into smaller parts and solve the easiest part first.",
    "I like to discuss ideas with my teammates before we decide, because they often see things I missed.",
    "In group projects I often end up organising the tasks and checking that everyone knows the deadline.",
    "Sometimes I prefer to work alone on the difficult parts and then share what I found with the group.",
    "When our project failed a test the night before the deadline I felt stressed but stayed focused.",
    "I made a list of everything that could be wrong and we checked each item one by one.",
    "Afterwards we talked about what went wrong so that it would not happen again in the next project.",
    "I learn best by building a small project with a new tool instead of only reading about it.",
    "I watch a short tutorial, take notes in my own words and then try the examples myself.",
    "If something still does not make sense I look for a different explanation or ask a friend.",
    "I enjoy trying new technologies even when I am not sure they will work out in the end.",
    "Being organised helps me, so I plan my week and set small goals for every day.",
    "I get nervous before presentations, but practising with friends makes me much more confident.",
    "I try to be patient with people in my team, especially when they are having a hard week.",
    "Honestly, I sometimes leave things until the last minute and then work very late to finish.",
    "I like quiet places for studying, because noise and people around me make it hard to focus.",
    "Talking to new people at events is fun for me and I often start the conversation myself.",
    "When someone criticises my work I first feel a bit hurt, but then I think about how to improve it.",
    "I keep a notebook of ideas for apps and projects that I would like to build one day.",
]


def payload(rng: random.Random) -> dict:
    instrument, key = psychometric.load_instrument(), sjt.load_key()
    questionnaire = {i["id"]: rng.randint(1, 5) for i in instrument["items"]}
    questionnaire.update({c["id"]: c["expected"] for c in instrument["attention_checks"]})
    choices = {s["id"]: rng.choice(s["options"])["id"] for s in key["scenarios"]}
    answers = []
    for _ in range(4):
        words = []
        while len(words) < 100:
            words += rng.choice(SENTENCES).split()
        answers.append(" ".join(words + [f"(note {uuid.uuid4().hex[:12]})"]))   # unique, even across runs
    return {"questionnaire": questionnaire, "sjt": choices, "answers": answers}


def timed_request(client: httpx.Client, body: dict) -> tuple[float, int]:
    start = time.perf_counter()
    try:
        status = client.post(ENDPOINT, json=body).status_code
    except httpx.HTTPError:
        status = 0
    return time.perf_counter() - start, status


def percentile(values: list[float], q: float) -> float:
    """Nearest-rank percentile (the value that q% of requests were at or below)."""
    ordered = sorted(values)
    return ordered[max(0, min(len(ordered), math.ceil(q / 100 * len(ordered))) - 1)]


def run_level(url: str, users: int, per_user: int, seed: int) -> dict:
    """``users`` students submitting at the same time, each ``per_user`` assessments one after another."""
    rng = random.Random(seed)
    bodies = [[payload(rng) for _ in range(per_user)] for _ in range(users)]

    def student(mine):
        with httpx.Client(base_url=url, timeout=120) as client:
            return [timed_request(client, b) for b in mine]

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=users) as pool:
        results = [r for rs in pool.map(student, bodies) for r in rs]
    wall = time.perf_counter() - start
    ok = [t for t, s in results if s == 200]
    return {"users": users, "requests": len(results), "errors": len(results) - len(ok), "wall": wall,
            "median": statistics.median(ok) if ok else float("nan"), "p95": percentile(ok, 95) if ok else float("nan"),
            "max": max(ok) if ok else float("nan"), "throughput": len(ok) / wall,
            "within_target": sum(t <= TARGET_SECONDS for t in ok) / len(results)}


def report(warmup: float, levels: list[dict], url: str, per_user: int, path: Path) -> None:
    rows = "\n".join(
        f"| {r['users']} | {r['requests']} | {r['errors']} | {r['median']:.2f} | **{r['p95']:.2f}** | {r['max']:.2f} | "
        f"{100 * r['within_target']:.0f}% | {r['throughput']:.2f} | {'yes' if r['p95'] <= TARGET_SECONDS and not r['errors'] else 'no'} |"
        for r in levels)
    path.write_text(f"""# Profile generation latency under load ({date.today().isoformat()})

Built by `load_test.py` against {url}. Each request is a complete assessment (50 statements, 10 scenarios, four
written answers of about 100 words) with different answers every time, sent to `POST {ENDPOINT}`. Target
(proposal Table 5): the 95th percentile at most {TARGET_SECONDS:.0f} seconds.

First request after start-up (loads the language model, excluded below): **{warmup:.1f} s**

| Students at the same time | Requests | Errors | Median (s) | 95th percentile (s) | Slowest (s) | Within {TARGET_SECONDS:.0f} s | Profiles per second | Target met |
|---|---|---|---|---|---|---|---|---|
{rows}

Each student sends {per_user} assessments one after another; all students start together.

Machine: {platform.processor() or platform.machine()}, {os.cpu_count()} logical CPUs, {platform.system()} {platform.release()},
Python {platform.python_version()}; the browser, other programs and the server share this machine.

Notes
* The text model runs on the CPU and is the slow part; requests are handled in parallel threads, so with many
  students at once each request waits for CPU time. Profiles per second shows the server's capacity.
* The first request after a restart loads the language model; the page tells the student it can take up to a
  minute. Pre-loading the model when the server starts would remove this wait.
* The deployed server's CPU will differ from this machine; re-run the test there.
""", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", required=True, help="a running backend, e.g. http://127.0.0.1:8020")
    ap.add_argument("--levels", type=int, nargs="+", default=[1, 5, 10, 20], help="students at the same time")
    ap.add_argument("--per-user", type=int, default=5, help="assessments per student")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=Path, default=HERE / "load_test.md")
    args = ap.parse_args()

    with httpx.Client(base_url=args.url, timeout=300) as client:
        warmup, status = timed_request(client, payload(random.Random(args.seed - 1)))
    if status != 200:
        raise SystemExit(f"The warm-up request failed (status {status}). Is the backend running at {args.url}?")
    print(f"warm-up (model load): {warmup:.1f} s", flush=True)
    levels = []
    for k, users in enumerate(args.levels):
        levels.append(run_level(args.url, users, args.per_user, args.seed + k))
        r = levels[-1]
        print(f"{users:>3} at once: median {r['median']:.2f} s, p95 {r['p95']:.2f} s, max {r['max']:.2f} s, "
              f"{r['errors']} errors", flush=True)
    report(warmup, levels, args.url, args.per_user, args.out)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
