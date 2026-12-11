# Owner: Dewmi - Component 04.
"""Batch 3 (Docker, REST API Design, AWS): proofs for every answer that can be computed, and the run / calculation /
structure-only split.

- Docker is never run (the Docker engine is not needed): image names, docker ps output, port and volume flags, the
  layer-cache rule, the Compose start order, the final stage of a multi-stage build, image sizes and .dockerignore
  patterns are proven by parsing the fixed text in Python (small models of the documented rules).
- REST API Design: the fixed HTTP text is parsed with the standard library (http.HTTPStatus, json, urllib.parse), and the
  fixed requests are replayed against a reference test app written to the lessons' rules (a tiny WSGI app served on
  127.0.0.1 inside the test, called with http.client or a raw socket). This shows that an answer matches a server that
  follows those rules; it is weaker than running against a real API, so it is counted as calculation, not as run.
- AWS: no AWS call and no account. Fixed CLI/JSON output, the deny-wins policy rule from cloud-i2 (extended to wildcard
  actions), ipaddress for security groups, graphlib for the CloudFormation order, arithmetic for made-up prices.
No test uses the internet. Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
    .venv\\Scripts\\python -m unittest tests.component04_roadmap.test_batch3_proofs -v
"""
import contextlib
import fnmatch
import ipaddress
import itertools
import json
import math
import re
import shlex
import socket
import threading
import unittest
from decimal import Decimal
from graphlib import TopologicalSorter
from http import HTTPStatus
from http.client import HTTPConnection
from urllib.parse import parse_qs, urlsplit
from wsgiref.simple_server import WSGIRequestHandler, make_server

from app.component04_roadmap import curriculum

from .test_batch2_proofs import policy_decision

BANK = curriculum.load()
BATCH3 = {"SK030": "Docker", "SK021": "REST API Design", "SK028": "AWS"}
TOPICS = {t["id"]: t for sid in BATCH3 for t in BANK[sid]}
EXERCISES = {e["id"]: e for t in TOPICS.values() for e in t["exercises"]}
QUESTIONS = {q["id"]: q for t in TOPICS.values() for q in t["quiz"] + t["diagnostic"]}

# How each batch-3 exercise is proven (README, "Batch 3 verification"). Nothing is run: Docker is never started, and the
# REST replays against the reference test app count as calculation.
RUN = set()
CALCULATION = {"docker-b1-e1", "docker-b2-e1", "docker-i1-e1", "docker-i1-e2", "docker-i2-e1", "docker-i2-e2",
               "docker-i3-e1", "docker-i3-e2", "docker-a1-e1", "docker-a1-e2", "docker-a1-e3",
               "rest-b1-e1", "rest-b1-e2", "rest-b1-e3", "rest-b2-e2", "rest-i1-e1", "rest-i1-e2", "rest-i2-e1", "rest-i2-e2",
               "rest-i2-e3", "rest-a1-e1", "rest-a1-e2", "rest-a2-e1", "rest-a2-e2", "rest-a2-e3",
               "aws-b1-e1", "aws-b1-e2", "aws-b2-e1", "aws-b2-e2", "aws-i1-e1", "aws-i1-e2", "aws-i2-e1", "aws-i2-e2",
               "aws-i2-e3", "aws-i3-e1", "aws-i3-e3", "aws-a1-e1", "aws-a1-e2"}
STRUCTURE_ONLY = {"docker-b1-e2", "docker-b1-e3", "docker-b2-e2", "docker-b2-e3", "docker-i1-e3", "docker-i2-e3",
                  "docker-i3-e3",
                  "rest-b2-e1", "rest-b2-e3", "rest-i1-e3", "rest-a1-e3",
                  "aws-b1-e3", "aws-b2-e3", "aws-i1-e3", "aws-i3-e2", "aws-a1-e3"}
SPLIT = {"SK030": (0, 11, 7), "SK021": (0, 14, 4), "SK028": (0, 13, 5)}     # run, calculation, structure only
VIDEOS = {"docker-b1": "cjXI-yxqGTI", "docker-b2": "pfO9kt2v3Pc", "docker-i1": "_nMpndIyaBU", "docker-i2": "A-ab9YrvriA",
          "docker-i3": "mqUUGNpRH4Q", "docker-a1": "70x5-DlGWe0", "rest-b1": "S7bOp3FHkVI", "rest-b2": "lsMQRaeKNDk",
          "rest-i1": "iUwvGvShySI", "rest-i2": "mvlzhBgGS4s", "rest-a1": "XpEyRVEOFuU", "rest-a2": "TgZnpp5wJWU",
          "aws-b1": "Fi1KaVrWYTE", "aws-b2": "Ey9waqflzI4", "aws-i1": "nLta1v0FjjA", "aws-i2": "mt32JEAxrA4",
          "aws-i3": "jrZRKZCWNXA", "aws-a1": "2gT1dvbppg8"}


def marked(ex):
    return ex["options"][ex["answer"]]


def marked_question(qid):
    q = QUESTIONS[qid]
    return q["options"][q["answer"]]


def fixed_lines(ex):
    lines = list(ex["lines"])
    lines[ex["answer"]] = ex["fix"]
    return lines


def money(value):
    return f"${Decimal(value).quantize(Decimal('0.01'))}"


class Batch3Split(unittest.TestCase):
    def test_every_exercise_has_one_proof_method_and_the_split_matches(self):
        self.assertEqual(len(EXERCISES), 54)
        self.assertEqual(RUN | CALCULATION | STRUCTURE_ONLY, set(EXERCISES))
        self.assertFalse(RUN & CALCULATION or RUN & STRUCTURE_ONLY or CALCULATION & STRUCTURE_ONLY)
        self.assertFalse({e for e in EXERCISES.values() if e["language"] in curriculum.RUNNABLE_LANGUAGES})  # never run
        for sid, (run, calc, structure) in SPLIT.items():
            ids = {e["id"] for t in BANK[sid] for e in t["exercises"]}
            self.assertEqual((len(ids & RUN), len(ids & CALCULATION), len(ids & STRUCTURE_ONLY)), (run, calc, structure), sid)
        self.assertEqual((len(RUN), len(CALCULATION), len(STRUCTURE_ONLY)), (0, 38, 16))

    def test_videos_are_the_approved_ones_and_marked_author_must_watch(self):
        self.assertEqual({tid: t["video"]["youtube_id"] for tid, t in TOPICS.items()}, VIDEOS)
        for t in TOPICS.values():
            video = t["video"]
            self.assertIs(video.get("author_must_watch"), True, t["id"])
            self.assertNotIn("minutes", video, t["id"])                 # no length until the author has watched it
            self.assertEqual(video["checked_on"], "2026-12-03", t["id"])
        others = {t["video"]["youtube_id"] for sid, ts in BANK.items() if sid not in BATCH3 for t in ts}
        self.assertFalse(set(VIDEOS.values()) & others)                 # no video is reused from another lesson


# ---------------------------------------------------------------------------------------------- Docker
def image_ref(ref):
    """The documented defaults: no registry -> docker.io, a one-part name -> library/, no tag -> latest."""
    first, _, rest = ref.partition("/")
    if rest and ("." in first or ":" in first or first == "localhost"):
        registry, name = first, rest
    else:
        registry, name = "docker.io", ref
    if registry == "docker.io" and "/" not in name:
        name = f"library/{name}"
    if ":" not in name.rsplit("/", 1)[-1]:
        name += ":latest"
    return f"{registry}/{name}"


def table_rows(text):
    """Rows of a fixed docker table (docker ps, docker images): columns are separated by two or more spaces."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    header = re.split(r"\s{2,}", lines[0])
    return [dict(zip(header, re.split(r"\s{2,}", line))) for line in lines[1:]]


def rebuilt_steps(dockerfile, changed_files):
    """A model of the documented build-cache rule: the cache is reused until the first step whose instruction changed or
    (COPY / ADD) whose copied files changed; that step and every later step are rebuilt. Only file changes are modelled."""
    steps = [line.strip() for line in dockerfile.splitlines() if re.match(r"^(FROM|WORKDIR|COPY|ADD|RUN|ENV|EXPOSE|CMD|USER) ",
                                                                         line.strip())]
    out, broken = [], False
    for step in steps:
        instruction, args = step.split(" ", 1)
        if not broken and instruction in ("COPY", "ADD"):
            sources = [a for a in args.split() if not a.startswith("--")][:-1]
            broken = any(src == "." or fnmatch.fnmatchcase(f, src) for src in sources for f in changed_files)
        if broken:
            out.append(step)
    return out


def run_volume_model(commands):
    """A model of the documented rule: files in a container's writable layer go with the container; files under a
    mounted named volume stay in the volume."""
    volumes, containers, outputs = {}, {}, []
    for line in commands.splitlines():
        words = shlex.split(line)
        if words[:2] == ["docker", "rm"]:
            del containers[words[2]]
            continue
        args, name, mounts, i = words[2:], None, {}, 0
        while args[i].startswith("-"):
            if args[i] == "--name":
                name, i = args[i + 1], i + 2
            elif args[i] == "-v":
                volume, path = args[i + 1].split(":")
                mounts[path] = volumes.setdefault(volume, {})
                i += 2
            else:
                i += 1
        layer = {}
        command = args[i + 1:]

        def place(path):
            for mount, store in mounts.items():
                if path.startswith(mount + "/"):
                    return store
            return layer
        if command[:2] == ["sh", "-c"]:
            text, path = re.fullmatch(r"echo (\S+) > (\S+)", command[2]).groups()
            place(path)[path] = text
        elif command[0] == "cat":
            outputs.append(place(command[1]).get(command[1], "No such file"))
        if name:
            containers[name] = layer
    return outputs


def compose_services(text):
    """{service: [services it depends on]} from the fixed compose text (services section only)."""
    services, section, current = {}, None, None
    for line in text.splitlines():
        if re.match(r"^\S.*:$", line):
            section, current = line[:-1], None
            continue
        if section != "services":
            continue
        found = re.match(r"^  ([\w-]+):\s*$", line)
        if found:
            current = found.group(1)
            services[current] = []
            continue
        depends = re.match(r"^\s+depends_on: \[(.*)\]$", line)
        if current and depends:
            services[current] = [s.strip() for s in depends.group(1).split(",")]
    return services


def unique_start_order(services):
    order = list(TopologicalSorter(services).static_order())
    unique = all(order[i] in services[order[i + 1]] for i in range(len(order) - 1))   # a chain: no other order exists
    return order, unique


def size_mb(text):
    number, unit = re.fullmatch(r"([\d.]+)(GB|MB)", text).groups()
    return Decimal(number) * (1000 if unit == "GB" else 1)                # docker images uses decimal units


class DockerProofs(unittest.TestCase):
    def test_image_references(self):
        for line in TOPICS["docker-b1"]["example"]["code"].splitlines()[:3]:
            short, full = (part.strip() for part in line.split("->"))
            self.assertEqual(image_ref(short), full)
        ex = EXERCISES["docker-b1-e1"]
        self.assertEqual(image_ref(ex["code"].split()[-1]), marked(ex))
        self.assertEqual(marked_question("docker-b1-q3"), image_ref("nginx"))

    def test_docker_ps_output(self):
        rows = table_rows(EXERCISES["docker-b2-e1"]["code"])
        self.assertEqual([r["NAMES"] for r in rows if r["STATUS"].startswith("Exited")], [marked(EXERCISES["docker-b2-e1"])])
        running = [r for r in rows if r["STATUS"].startswith("Up")]
        self.assertEqual((len(running), len(rows)), (2, 3))                      # docker-b2-q2: ps shows 2, ps -a shows 3
        self.assertEqual(marked_question("docker-b2-q2"), "A stopped (exited) container")

    def test_build_cache(self):
        ex = EXERCISES["docker-i1-e1"]
        rebuilt = rebuilt_steps(ex["code"], {"app.py"})
        self.assertEqual(rebuilt, ["COPY . .", "RUN pip install -r requirements.txt", "CMD [\"python\", \"app.py\"]"])
        self.assertTrue(marked(ex).startswith("COPY . . and every step after it"))
        ex = EXERCISES["docker-i1-e2"]
        original, repaired = "\n".join(ex["lines"]), "\n".join(fixed_lines(ex))
        install = "RUN pip install -r requirements.txt"
        self.assertEqual(rebuilt_steps(original, {"app.py"})[0], ex["lines"][ex["answer"]])
        self.assertIn(install, rebuilt_steps(original, {"app.py"}))
        self.assertNotIn(install, rebuilt_steps(repaired, {"app.py"}))            # after the fix a code change skips it
        self.assertIn(install, rebuilt_steps(repaired, {"requirements.txt"}))    # and a new library still reinstalls
        example = TOPICS["docker-i1"]["example"]["code"]
        self.assertEqual(rebuilt_steps(example, {"app.py"})[0], marked_question("docker-i1-q3"))
        self.assertEqual(rebuilt_steps(example, {"requirements.txt"})[0], "COPY requirements.txt .")

    def test_ports_and_volumes(self):
        ex = EXERCISES["docker-i2-e1"]
        host, container = re.search(r"-p (\d+):(\d+)", ex["code"]).groups()
        self.assertEqual((marked(ex), container), (f"http://localhost:{host}", "80"))
        host, container = re.search(r"-p (\d+):(\d+)", QUESTIONS["docker-i2-q1"]["prompt"]).groups()
        self.assertEqual(marked_question("docker-i2-q1"), container)
        ex = EXERCISES["docker-i2-e2"]
        self.assertEqual(run_volume_model(ex["code"]), [marked(ex)])
        without_volume = ex["code"].replace(" -v notes:/data", "")
        self.assertEqual(run_volume_model(without_volume), ["No such file"])   # the writable layer went with docker rm

    def test_compose(self):
        ex = EXERCISES["docker-i3-e1"]
        order, unique = unique_start_order(compose_services(ex["code"]))
        self.assertTrue(unique)
        self.assertEqual(", ".join(order), marked(ex))
        example = TOPICS["docker-i3"]["example"]["code"]
        services = compose_services(example)
        self.assertEqual(set(services), {"web", "api", "db"})                     # the top-level volumes: is not a service
        order, unique = unique_start_order(services)
        self.assertTrue(unique)
        self.assertEqual(order[0], marked_question("docker-i3-q3"))
        ex = EXERCISES["docker-i3-e2"]

        def database_host(lines):
            url = next(line.split(": ", 1)[1] for line in lines if "DATABASE_URL:" in line)
            return urlsplit(url).hostname
        names = set(compose_services("\n".join(ex["lines"])))
        self.assertNotIn(database_host(ex["lines"]), names)
        self.assertIn(database_host(fixed_lines(ex)), names)
        self.assertIn(urlsplit(re.search(r"DATABASE_URL: (\S+)", example).group(1)).hostname, services)

    def test_production_images(self):
        last_from = lambda text: re.findall(r"^FROM (\S+)", text, re.M)[-1]
        self.assertEqual(last_from(EXERCISES["docker-a1-e1"]["code"]), marked(EXERCISES["docker-a1-e1"]))
        prompt = QUESTIONS["docker-a1-d1"]["prompt"]
        self.assertEqual(re.findall(r"FROM (\S+)", prompt)[-1], marked_question("docker-a1-d1"))
        ex = EXERCISES["docker-a1-e2"]
        sizes = {r["TAG"]: size_mb(r["SIZE"]) for r in table_rows(ex["code"])}
        ratio = sizes["single"] / sizes["multi"]
        self.assertEqual(marked(ex), f"About {round(ratio)} times")
        self.assertIn(f"about {round(ratio)} times smaller", TOPICS["docker-a1"]["example"]["steps"][3])
        ex = EXERCISES["docker-a1-e3"]
        ignored = lambda name, patterns: any(fnmatch.fnmatchcase(name, p) for p in patterns)
        self.assertFalse(ignored(".env", ex["lines"]))                           # the wrong line lets .env through
        self.assertTrue(ignored(".env", fixed_lines(ex)))
        for name in ("node_modules", ".git", "error.log", "dist"):
            self.assertTrue(ignored(name, fixed_lines(ex)), name)
        self.assertFalse(ignored("app.js", fixed_lines(ex)))


# ---------------------------------------------------------------------------------------------- REST API Design
SAFE = {"GET", "HEAD", "OPTIONS", "TRACE"}                                   # RFC 9110 section 9.2.1
IDEMPOTENT = SAFE | {"PUT", "DELETE"}                                         # RFC 9110 section 9.2.2
TOKENS = {"viewer-token": "viewer", "admin-token": "admin"}


class ReferenceApp:
    """A reference test app written to the lessons' rules (not a real API): products 1-3 with versioned ETags, users 1-2,
    95 books, orders protected by bearer tokens (viewers read, admins delete)."""

    def __init__(self):
        self.products = {i: {"id": i, "name": f"Product {i}"} for i in (1, 2, 3)}
        self.versions = {i: 1 for i in self.products}
        self.users = {1: {"name": "Ama"}, 2: {"name": "Ben"}}
        self.books = list(range(1, 96))
        self.orders = {5: {"id": 5, "item": "pen"}}

    def __call__(self, environ, start_response):
        method, path = environ["REQUEST_METHOD"], environ["PATH_INFO"]
        query = {k: v[0] for k, v in parse_qs(environ.get("QUERY_STRING", "")).items()}
        size = int(environ.get("CONTENT_LENGTH") or 0)
        raw = environ["wsgi.input"].read(size) if size else b""
        code, headers, body = self.handle(method, path, query, environ, raw)
        payload = b"" if body is None else json.dumps(body).encode()
        headers = list(headers) + ([("Content-Type", "application/json")] if body is not None else [])
        start_response(f"{code} {HTTPStatus(code).phrase}", headers)
        return [payload]

    def json_body(self, environ, raw):
        if environ.get("CONTENT_TYPE") != "application/json":
            return None
        try:
            return json.loads(raw.decode())
        except ValueError:
            return None

    def handle(self, method, path, query, environ, raw):
        parts = path.strip("/").split("/")
        problem = lambda code, detail: (code, [], {"title": HTTPStatus(code).phrase, "status": code, "detail": detail})
        if parts[:2] == ["api", "orders"]:
            if len(parts) == 2 and method == "POST":
                body = self.json_body(environ, raw)
                if not isinstance(body, dict) or "item" not in body:
                    return problem(400, "The body is not a valid order")
                return 201, [("Location", "/api/orders/17")], {"id": 17, **body}
            token = (environ.get("HTTP_AUTHORIZATION") or "").removeprefix("Bearer ")
            role = TOKENS.get(token)
            if role is None:
                return 401, [("WWW-Authenticate", "Bearer")], {"title": "Unauthorized", "status": 401}
            order = int(parts[2])
            if method == "GET":
                return 200, [], self.orders[order]
            if method == "DELETE":
                if role != "admin":
                    return problem(403, "Viewers may only read orders")
                self.orders.pop(order, None)
                return 204, [], None
        if parts[:2] == ["api", "users"]:
            if len(parts) == 2 and method == "GET":
                return 200, [], [{"id": i, **u} for i, u in sorted(self.users.items())]
            if len(parts) == 2 and method == "POST":
                new = max(self.users) + 1
                self.users[new] = self.json_body(environ, raw)
                return 201, [("Location", f"/api/users/{new}")], {"id": new}
            if len(parts) == 3 and method == "PUT":
                uid = int(parts[2])
                created = uid not in self.users
                self.users[uid] = self.json_body(environ, raw)
                return (201 if created else 200), [], {"id": uid, **self.users[uid]}
        if parts[:2] == ["api", "products"]:
            if len(parts) == 2 and method == "POST":
                body = self.json_body(environ, raw)
                if not isinstance(body, dict) or "name" not in body:
                    return problem(400, "The body is not valid JSON")
                new = max(self.products) + 1
                self.products[new], self.versions[new] = {"id": new, **body}, 1
                return 201, [("Location", f"/api/products/{new}")], self.products[new]
            pid = int(parts[2])
            if pid not in self.products:
                return problem(404, f"No product {pid}")
            etag = f"\"v{self.versions[pid]}\""
            if method == "GET":
                if environ.get("HTTP_IF_NONE_MATCH") == etag:
                    return 304, [("ETag", etag)], None
                return 200, [("ETag", etag)], self.products[pid]
            if method == "PUT":
                if environ.get("HTTP_IF_MATCH") not in (None, etag):
                    return problem(412, "The product changed since that version")
                self.versions[pid] += 1
                return 200, [("ETag", f"\"v{self.versions[pid]}\"")], self.products[pid]
        if parts[:2] == ["api", "books"] and method == "GET":
            page, limit = int(query.get("page", 1)), int(query.get("limit", 20))
            items = self.books[(page - 1) * limit: page * limit]
            pages = math.ceil(len(self.books) / limit)
            nxt = f"/api/books?page={page + 1}&limit={limit}" if page < pages else None
            return 200, [], {"page": page, "limit": limit, "total": len(self.books), "pages": pages, "next": nxt,
                             "items": [{"id": i} for i in items]}
        return problem(404, "No such route")


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        pass


@contextlib.contextmanager
def reference_server():
    """The reference test app on 127.0.0.1 (a free port), for the duration of one test."""
    app = ReferenceApp()
    httpd = make_server("127.0.0.1", 0, app, handler_class=QuietHandler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield httpd.server_port
    finally:
        httpd.shutdown()
        httpd.server_close()


def send(port, method, path, headers=None, body=None):
    """(status code, reason, headers, parsed JSON body or None) for one request to the reference test app."""
    connection = HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        data = response.read()
        return response.status, response.reason, dict(response.getheaders()), json.loads(data) if data else None
    finally:
        connection.close()


def parse_request(text):
    """(method, target, headers, body) from a fixed raw request in an exercise."""
    head, _, body = text.partition("\n\n")
    lines = head.splitlines()
    method, target, _ = lines[0].split()
    headers = dict(line.split(": ", 1) for line in lines[1:])
    return method, target, headers, body.encode() if body else None


def replay(port, text):
    method, target, headers, body = parse_request(text)
    status, reason, _, _ = send(port, method, target, headers, body)
    return f"HTTP/1.1 {status} {reason}"


def raw_status(port, data):
    """The status code the reference test app returns for raw request bytes, or None when it sends no response."""
    with socket.create_connection(("127.0.0.1", port), timeout=10) as sock:
        sock.sendall(data)
        sock.shutdown(socket.SHUT_WR)
        chunks = []
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
    found = re.match(rb"HTTP/\d\.\d (\d{3})", b"".join(chunks))
    return int(found.group(1)) if found else None


def fixed_window(limit, window, times):
    """(status, Retry-After) for the last request, with a fixed-window rate limit (a model of the lesson's rule)."""
    counts = {}
    for t in times:
        start = t // window * window
        counts[start] = counts.get(start, 0) + 1
        if counts[start] > limit:
            result = (429, start + window - t)
        else:
            result = (200, None)
    return result


class RestProofs(unittest.TestCase):
    def test_messages(self):
        ex = EXERCISES["rest-b1-e1"]
        head, _, body = ex["code"].partition("\n\n")
        status_line, *header_lines = head.splitlines()
        headers = dict(line.split(": ", 1) for line in header_lines)
        code = int(status_line.split()[1])
        self.assertEqual(HTTPStatus(code).phrase, status_line.split(" ", 2)[2])
        self.assertEqual(int(headers["Content-Length"]), len(body.encode()))
        json.loads(body)
        self.assertEqual(marked(ex), f"{code}, {'JSON' if headers['Content-Type'] == 'application/json' else 'HTML'}")
        ex = EXERCISES["rest-b1-e2"]
        body = ex["code"].partition("\n\n")[2]
        self.assertEqual(ex["answers"], [str(len(body.encode()))])
        example = TOPICS["rest-b1"]["example"]["code"]
        request, _, rest = example.partition("\n\nHTTP/1.1")
        method, target, headers, body = parse_request(request)
        self.assertEqual(int(headers["Content-Length"]), len(body.strip()))
        with reference_server() as port:
            status, reason, response_headers, _ = send(port, method, target, headers, body.strip())
        self.assertEqual(f"HTTP/1.1 {status} {reason}", "HTTP/1.1" + rest.splitlines()[0])
        self.assertIn(f"Location: {response_headers['Location']}", example)
        self.assertEqual(marked_question("rest-b1-q2"), "The status code")

    def test_request_part_order_is_the_only_one_accepted(self):
        ex = EXERCISES["rest-b1-e3"]
        body = b'{"item": "pen", "qty": 2}'
        parts = {ex["lines"][0]: b"POST /api/orders HTTP/1.1\r\n",
                 ex["lines"][1]: b"Host: shop.example\r\nContent-Type: application/json\r\nContent-Length: %d\r\n"
                                 b"Connection: close\r\n" % len(body),
                 ex["lines"][2]: b"\r\n",
                 ex["lines"][3]: body}
        self.assertIn(body.decode(), ex["lines"][3])
        with reference_server() as port:
            results = {order: raw_status(port, b"".join(parts[line] for line in order))
                       for order in itertools.permutations(ex["lines"])}
        self.assertEqual(results[tuple(ex["lines"])], 201)
        self.assertEqual([o for o, status in results.items() if status == 201], [tuple(ex["lines"])])

    def test_methods_and_idempotency(self):
        self.assertIn(marked_question("rest-b2-q1"), SAFE)
        q = QUESTIONS["rest-b2-q2"]
        self.assertEqual([o for o in q["options"] if o not in IDEMPOTENT], [marked_question("rest-b2-q2")])
        ex = EXERCISES["rest-b2-e2"]
        with reference_server() as port:
            for line in ex["code"].splitlines():
                method, path, *rest = line.split(maxsplit=2)
                body = rest[0].split("  ")[0].encode() if rest else None
                status, _, _, data = send(port, method, path, {"Content-Type": "application/json"} if body else {}, body)
            self.assertEqual(str(len(data)), marked(ex))
            # Repeating a PUT leaves the same state; repeating a POST does not.
            before = send(port, "GET", "/api/users")[3]
            send(port, "PUT", "/api/users/7", {"Content-Type": "application/json"}, b'{"name": "Ben"}')
            self.assertEqual(send(port, "GET", "/api/users")[3], before)
            send(port, "POST", "/api/users", {"Content-Type": "application/json"}, b'{"name": "Ama"}')
            self.assertEqual(len(send(port, "GET", "/api/users")[3]), len(before) + 1)

    def test_status_codes(self):
        with reference_server() as port:
            for eid in ("rest-i1-e1", "rest-i1-e2"):
                self.assertEqual(replay(port, EXERCISES[eid]["code"]), marked(EXERCISES[eid]), eid)
        with reference_server() as port:                                 # the worked example starts from products 1-3
            example = TOPICS["rest-i1"]["example"]["code"]
            status, _, headers, _ = send(port, "POST", "/api/products", {"Content-Type": "application/json"},
                                         b'{"name": "Lamp", "price": 2000}')
            self.assertEqual(status, 201)
            self.assertIn(f"201 Created, Location: {headers['Location']}", example)
            status, _, _, problem = send(port, "GET", "/api/products/999")
            self.assertEqual((status, problem["title"], problem["status"]), (404, "Not Found", 404))
            status, _, _, problem = send(port, "POST", "/api/products", {"Content-Type": "application/json"},
                                         b'{"name": "Lamp", "price": ')
            self.assertEqual((status, problem["title"]), (400, "Bad Request"))
        ex = EXERCISES["rest-i1-e3"]
        for line in ex["lines"] + [ex["fix"]]:                       # every number and phrase pair is the standard one
            code, phrase = re.match(r"(\d{3}) (.+?) - ", line).groups()
            self.assertEqual(HTTPStatus(int(code)).phrase, phrase, line)
        self.assertTrue(marked_question("rest-i1-q2").startswith(f"A server error ({503 // 100}xx)"))

    def test_pagination_and_json(self):
        ex = EXERCISES["rest-i2-e1"]
        with reference_server() as port:
            _, target, _, _ = parse_request(ex["code"])
            data = send(port, "GET", target)[3]
            self.assertEqual(f"{data['items'][0]['id']} to {data['items'][-1]['id']}", marked(ex))
            query = {k: int(v[0]) for k, v in parse_qs(urlsplit(target).query).items()}
            self.assertEqual(data["items"][0]["id"], (query["page"] - 1) * query["limit"] + 1)
            example = send(port, "GET", "/api/books?page=2&limit=20")[3]
            last = send(port, "GET", f"/api/books?page={example['pages']}&limit=20")[3]
        code = TOPICS["rest-i2"]["example"]["code"]
        for key in ("page", "limit", "total", "pages"):
            self.assertIn(f"\"{key}\": {example[key]}", code)
        self.assertIn(f"\"next\": \"{example['next']}\"", code)
        self.assertEqual(len(last["items"]), 15)
        self.assertEqual(EXERCISES["rest-i2-e2"]["answers"][0], str(math.ceil(95 / 20)))
        ex = EXERCISES["rest-i2-e3"]
        with self.assertRaises(ValueError):
            json.loads("\n".join(ex["lines"]))
        self.assertEqual(json.loads("\n".join(fixed_lines(ex)))["limit"], 20)
        self.assertEqual(marked_question("rest-i2-q1"), str((3 - 1) * 10))
        valid = []
        for option in QUESTIONS["rest-i2-d1"]["options"]:
            try:
                json.loads(option)
                valid.append(option)
            except ValueError:
                pass
        self.assertEqual(valid, [marked_question("rest-i2-d1")])
        self.assertEqual(marked_question("rest-i2-d2"), str(math.ceil(45 / 10)))

    def test_authentication_and_rate_limits(self):
        with reference_server() as port:
            self.assertEqual(replay(port, EXERCISES["rest-a1-e1"]["code"]), marked(EXERCISES["rest-a1-e1"]))
            for line in TOPICS["rest-a1"]["example"]["code"].splitlines():
                method, path, who, expected = re.fullmatch(r"(\w+)\s+(\S+)\s+(\(no token\)|Bearer \S+)\s+-> (.+)", line).groups()
                headers = {} if who == "(no token)" else {"Authorization": who}
                status, reason, response_headers, _ = send(port, method, path, headers)
                self.assertEqual(f"{status} {reason}", expected, line)
                if status == 401:
                    self.assertEqual(response_headers["WWW-Authenticate"], "Bearer")
            status, reason, _, _ = send(port, "GET", "/api/orders/5")
            self.assertEqual(f"{status} {reason}", marked_question("rest-a1-q1"))
        ex = EXERCISES["rest-a1-e2"]
        sent = [int(i * 40 / 99) for i in range(100)]                  # 100 requests between second 0 and second 40
        status, retry = fixed_window(100, 60, sent + [45])
        self.assertEqual(marked(ex), f"{status} {HTTPStatus(status).phrase}, Retry-After: {retry}")
        self.assertEqual(fixed_window(100, 60, sent + [60]), (200, None))  # the next minute starts a new window

    def test_caching_and_conditional_requests(self):
        with reference_server() as port:
            status, _, headers, _ = send(port, "GET", "/api/products/1")
            self.assertIn(f"ETag: {headers['ETag']}", EXERCISES["rest-a2-e1"]["code"])
            status, reason, _, body = send(port, "GET", "/api/products/1", {"If-None-Match": headers["ETag"]})
            self.assertEqual((f"{status} {reason}", body), (marked(EXERCISES["rest-a2-e1"]), None))
        pattern = (r"Client (\w): (GET|PUT) (\S+)(?:\s+(If-None-Match|If-Match): (\"\w+\"))?\s+->\s+"
                   r"(?:(\d{3}) ([^,]+?))?(?:,\s*)?(?:ETag: (\"\w+\"))?\s*$")
        for text in (TOPICS["rest-a2"]["example"]["code"], EXERCISES["rest-a2-e2"]["code"]):
            with reference_server() as port:
                for line in text.splitlines():
                    if "->" not in line:                                       # the last line of the exercise: the question
                        client, method, path, header, value = re.fullmatch(
                            r"Client (\w): (GET|PUT) (\S+)\s+(If-Match): (\"\w+\")", line).groups()
                        status, reason, _, _ = send(port, method, path, {header: value})
                        self.assertEqual(f"{status} {reason}", marked(EXERCISES["rest-a2-e2"]))
                        continue
                    _, method, path, header, value, code, reason, etag = re.fullmatch(pattern, line).groups()
                    status, got_reason, headers, _ = send(port, method, path, {header: value} if header else {})
                    if code:
                        self.assertEqual(f"{status} {got_reason}", f"{code} {reason}", line)
                    if etag:
                        self.assertEqual(headers["ETag"], etag, line)
        self.assertEqual(EXERCISES["rest-a2-e3"]["answers"], [str(10 * 60)])
        self.assertEqual(marked_question("rest-a2-q2"), f"Cache-Control: max-age={60 * 60}")


# ---------------------------------------------------------------------------------------------- AWS
def arn_parts(arn):
    _, partition, service, region, account, resource = arn.split(":", 5)
    return dict(partition=partition, service=service, region=region, account=account, resource=resource)


def iam_decision(policy, action, resource):
    """The cloud-i2 rule (default deny, an Allow grants, an explicit Deny wins), with wildcard actions as on AWS.
    A model of the documented rule, not a call to AWS."""
    effects = set()
    for statement in policy["Statement"]:
        actions = statement["Action"] if isinstance(statement["Action"], list) else [statement["Action"]]
        resources = statement["Resource"] if isinstance(statement["Resource"], list) else [statement["Resource"]]
        if (any(fnmatch.fnmatchcase(action, a) for a in actions)
                and any(fnmatch.fnmatchcase(resource, r) for r in resources)):
            effects.add(statement["Effect"])
    return "Deny" if "Deny" in effects else "Allow" if "Allow" in effects else "Default deny"


def security_group(text):
    return [(int(port), ipaddress.ip_network(source))
            for port, source in re.findall(r"^\w+\s+(\d+)\s+(\d+\.\d+\.\d+\.\d+/\d+)$", text, re.M)]


def allowed(rules, address, port):
    return any(p == port and ipaddress.ip_address(address) in net for p, net in rules)


def alarm_state(datapoints, threshold, m, n):
    """A model of 'M out of N datapoints': ALARM when at least M of the last N datapoints breach the threshold."""
    last = datapoints[-n:]
    if len(last) < n:
        return "INSUFFICIENT_DATA"
    return "ALARM" if sum(d > threshold for d in last) >= m else "OK"


def alarm_from_text(text):
    threshold, m, n = map(int, re.search(r"> (\d+) for (\d+) out of (\d+)", text).groups())
    datapoints = [int(d) for d in re.search(r"oldest first\W+(?:are )?(\d[\d, ]*\d)", text).group(1).split(",")]
    return alarm_state(datapoints, threshold, m, n)


def template_dependencies(template):
    def refs(value):
        if isinstance(value, dict):
            if set(value) == {"Ref"}:
                return {value["Ref"]}
            return set().union(*(refs(v) for v in value.values())) if value else set()
        if isinstance(value, list):
            return set().union(*(refs(v) for v in value)) if value else set()
        return set()
    resources = template["Resources"]
    return {name: refs(body.get("Properties", {})) | set(body.get("DependsOn", [])) for name, body in resources.items()}


class AwsProofs(unittest.TestCase):
    def test_arns_and_zones(self):
        ex = EXERCISES["aws-b1-e1"]
        self.assertEqual(arn_parts(ex["code"])["region"], marked(ex))
        arn = re.search(r"arn:\S+", QUESTIONS["aws-b1-q2"]["prompt"]).group(0).rstrip(",")
        self.assertEqual(arn_parts(arn)["region"], marked_question("aws-b1-q2"))
        for line in TOPICS["aws-b1"]["example"]["code"].splitlines()[1:]:
            arn, shown = (part.strip() for part in line.split("->"))
            parts = arn_parts(arn)
            expected = f"service {parts['service']}, region {parts['region'] or '-'}, account {parts['account'] or '-'}"
            self.assertEqual(shown, expected)
        region = re.compile(r"[a-z]{2}(-[a-z]+)+-\d")
        self.assertTrue(region.fullmatch("us-east-1a"[:-1]) and not region.fullmatch("us-east-1a"))
        self.assertEqual(marked_question("aws-b1-q1"), "An availability zone")
        ex = EXERCISES["aws-b1-e2"]
        zones = json.loads(ex["code"].split("\n", 1)[1])["AvailabilityZones"]
        self.assertEqual(str(sum(z["State"] == "available" for z in zones)), marked(ex))

    def test_iam_policies(self):
        ex = EXERCISES["aws-b2-e1"]
        policy = json.loads(ex["code"])
        self.assertEqual(iam_decision(policy, "s3:DeleteObject", "arn:aws:s3:::shop-data/reports/1.csv"), "Deny")
        self.assertTrue(marked(ex).startswith("Denied: an explicit Deny wins"))
        self.assertEqual(iam_decision(policy, "s3:GetObject", "arn:aws:s3:::shop-data/reports/1.csv"), "Allow")
        code = TOPICS["aws-b2"]["example"]["code"]
        document, _, checks = code.rpartition("}\n")
        policy = json.loads(document + "}")
        expected = {"Allow": "Allow", "Deny": "Deny", "Default": "Default deny"}
        for line in checks.splitlines():
            action, key, verdict = re.fullmatch(r"(\S+) (\S+)\s+-> (\w+).*", line).groups()
            self.assertEqual(iam_decision(policy, action, f"arn:aws:s3:::shop-data/{key}"), expected[verdict], line)
        ex = EXERCISES["aws-b2-e2"]
        target = ("s3:GetObject", "arn:aws:s3:::shop-data/reports/2026-11.csv")
        self.assertEqual(iam_decision(json.loads("\n".join(ex["lines"])), *target), "Default deny")
        self.assertEqual(iam_decision(json.loads("\n".join(fixed_lines(ex))), *target), "Allow")
        self.assertTrue(fnmatch.fnmatchcase("s3:GetObject", "s3:Get*"))                         # aws-b2-q1
        both = {"Statement": [{"Effect": "Allow", "Action": "s3:*", "Resource": "arn:aws:s3:::b/*"},
                              {"Effect": "Deny", "Action": "s3:DeleteObject", "Resource": "arn:aws:s3:::b/*"}]}
        self.assertEqual(iam_decision(both, "s3:DeleteObject", "arn:aws:s3:::b/x"), "Deny")     # aws-b2-q2
        self.assertEqual(iam_decision({"Statement": []}, "dynamodb:PutItem", "arn:aws:dynamodb:x"), "Default deny")
        # The same rule as the batch-2 model (cloud-i2) when the action matches.
        pairs = [("Allow", "shop-data/reports/*"), ("Deny", "shop-data/reports/secret/*")]
        as_policy = {"Statement": [{"Effect": e, "Action": "s3:GetObject", "Resource": r} for e, r in pairs]}
        for resource in ("shop-data/reports/a.csv", "shop-data/reports/secret/b.csv", "shop-data/orders/c.csv"):
            self.assertEqual(iam_decision(as_policy, "s3:GetObject", resource), policy_decision(pairs, resource))

    def test_ec2_costs_and_security_groups(self):
        ex = EXERCISES["aws-i1-e1"]
        on_demand, committed = Decimal("0.05") * 720, Decimal("0.03") * 720
        self.assertEqual(marked(ex), money(on_demand - committed))
        example = TOPICS["aws-i1"]["example"]
        for value in (on_demand, committed):
            self.assertIn(money(value), example["code"])
        self.assertIn(money(on_demand - committed), example["steps"][3])
        self.assertEqual(marked_question("aws-i1-d2"), money(Decimal("0.0416") * 720))
        for text in (EXERCISES["aws-i1-e2"]["code"], example["code"]):
            rules = security_group(text)
            self.assertFalse(allowed(rules, "198.51.100.7", 22))
            self.assertTrue(allowed(rules, "198.51.100.7", 443))
            self.assertTrue(allowed(rules, "203.0.113.50", 22))                               # aws-i1-q2
        self.assertTrue(marked(EXERCISES["aws-i1-e2"]).startswith("No: SSH is allowed only from 203.0.113.0/24"))
        self.assertTrue(marked_question("aws-i1-q2").startswith("Yes"))

    def test_s3(self):
        ex = EXERCISES["aws-i2-e1"]
        keys = [line.split()[-1] for line in ex["code"].splitlines()[1:]]
        self.assertEqual(str(sum(k.startswith("reports/2026/") for k in keys)), marked(ex))
        prompt_keys = re.findall(r"(?:reports|logs)/[\w/]+\.\w+", QUESTIONS["aws-i2-q1"]["prompt"])
        self.assertEqual(len(prompt_keys), 4)
        self.assertEqual(str(sum(k.startswith("reports/2026/") for k in prompt_keys)), marked_question("aws-i2-q1"))
        self.assertEqual(marked(EXERCISES["aws-i2-e2"]), money(500 * (Decimal("0.023") - Decimal("0.004"))))
        self.assertEqual(marked_question("aws-i2-q2"), money(200 * Decimal("0.023")))
        self.assertIn(f"= {money(500 * Decimal('0.023'))} a month", TOPICS["aws-i2"]["example"]["code"])

        def lifecycle_problems(lines):
            steps = [(i, int(days), action) for i, line in enumerate(lines)
                     for days, action in re.findall(r"After (\d+) days: (move|delete)", line)]
            moves = [(i, d) for i, d, a in steps if a == "move"]
            wrong = [i for (_, a), (i, b) in zip(moves, moves[1:]) if b <= a]
            wrong += [i for i, d, a in steps if a == "delete" and (d < 365 or d <= max(m for _, m in moves))]
            return wrong
        ex = EXERCISES["aws-i2-e3"]
        self.assertEqual(lifecycle_problems(ex["lines"]), [ex["answer"]])
        self.assertEqual(lifecycle_problems(fixed_lines(ex)), [])
        days = [int(d) for d in re.findall(r"after (\d+) days", TOPICS["aws-i2"]["example"]["code"])]
        self.assertEqual(days, sorted(days))

    def test_serverless(self):
        gb_seconds = Decimal(1_000_000) * Decimal("0.2") * Decimal("0.5")
        self.assertEqual(marked(EXERCISES["aws-i3-e1"]), money(gb_seconds * Decimal("0.0000167")))
        code = TOPICS["aws-i3"]["example"]["code"]
        self.assertIn(f"= {gb_seconds:,.0f} GB-seconds", code)
        self.assertIn(f"= {money(gb_seconds * Decimal('0.0000167'))} a month", code)
        self.assertEqual(marked_question("aws-i3-q1"), f"{Decimal(2) * Decimal('0.5'):.0f}")

        def overwritten(lines):
            seen, out = set(), []
            for i, line in enumerate(lines):
                item = json.loads(line)
                key = (item["user_id"], item["order_date"])
                if key in seen:
                    out.append(i)
                seen.add(key)
            return out
        ex = EXERCISES["aws-i3-e3"]
        self.assertEqual(overwritten(ex["lines"]), [ex["answer"]])
        self.assertEqual(overwritten(fixed_lines(ex)), [])

    def test_reliability(self):
        ex = EXERCISES["aws-a1-e1"]
        self.assertEqual(alarm_from_text(ex["code"]), marked(ex))
        self.assertEqual(alarm_from_text(QUESTIONS["aws-a1-d1"]["prompt"]), marked_question("aws-a1-d1"))
        self.assertEqual(str(min(max(9, 2), 6)), marked_question("aws-a1-q1"))
        ex = EXERCISES["aws-a1-e2"]
        dependencies = template_dependencies(json.loads(ex["code"]))
        self.assertEqual([name for name, deps in dependencies.items() if not deps], [marked(ex)])
        self.assertEqual(list(TopologicalSorter(dependencies).static_order())[-1], "WebServer")
        example = TOPICS["aws-a1"]["example"]["code"]
        document, _, order_line = example.rpartition("\n")
        dependencies = template_dependencies(json.loads(document))
        self.assertEqual(dependencies, {"ShopVPC": set(), "SubnetA": {"ShopVPC"}, "SubnetB": {"ShopVPC"},
                                        "WebGroup": {"SubnetA", "SubnetB"}})
        self.assertEqual(order_line, "Creation order: ShopVPC -> SubnetA and SubnetB (in parallel) -> WebGroup")


if __name__ == "__main__":
    unittest.main()
