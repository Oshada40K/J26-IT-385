# Owner: Dewmi - Component 04.
"""Runs the interactive exercises' code so their answers are checked by execution, not only by structure.

Python: every program runs in ONE separate interpreter (python -I, empty temporary working directory, time limit), each
with its own globals and captured stdout. Its "observed output" is stdout (stripped) or, when it raises, the exception's
type name (e.g. TypeError), which is how the exercises show errors.
SQL: an in-memory sqlite3 database built from the exercise's setup script; result rows are written as
"value, value; value, value" (NULL for None), the format used in the exercise options. An exercise whose correct program
has more than one statement (sql_is_script, lesson batch 4: an upsert, then a SELECT) runs as a script: its statements,
split with sqlite3.complete_statement (so a ';' inside a string literal never splits), run in order, and the rows of the
last one are shown. Every other SQL exercise runs exactly as before: one statement, db.execute(query).
JavaScript: every program runs as its own `node` process (empty temporary folder, time limit) as a CommonJS script, so
plain browser-style code behaves as in a <script>; uncaught errors (also in callbacks and rejected promises) end it and
are shown by the error's class name (TypeError). When the exercise's setup starts with "// file: name.mjs", it is an ES
module: setup is saved as name.mjs and the program as main.mjs, which imports it (the student sees both).
Java: all programs of one check run in ONE JVM (JavaExerciseRunner.java, compiled in memory with javax.tools). A program
without "static void main" is a snippet: it runs inside Main.main, after java.util / java.util.function /
java.util.stream imports, with the exercise's setup (helper classes, records, interfaces) placed before class Main.
Uncaught exceptions are shown by their simple name (ArithmeticException); code that does not compile by "compile error".
Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author (JavaScript/Java).
Shell (Linux lessons): every program runs in GNU bash in its own new temporary folder after the exercise's setup (see
run_shell); the observed output is stdout (stripped).
JSX (React lessons, batch 4): every program runs as its own `node` process. A small harness compiles it with the esbuild
that ships with the frontend's Vite (transformSync, loader jsx, the automatic JSX runtime, CommonJS output) and runs it
with modules resolved from frontend/node_modules, so `import { renderToStaticMarkup } from "react-dom/server"` uses the
project's real React. Nothing is installed: when node, react, react-dom or esbuild is missing, missing_tool("jsx") names
it and the checks are skipped as not verified. Code esbuild cannot compile is shown as SyntaxError; uncaught errors by
their class name, as for JavaScript. Server rendering renders once (no clicks, no effects), so click and effect
behaviour is never claimed as run.
TypeScript (lesson batch 5): every program runs as its own `node` process after the same esbuild (frontend/node_modules)
removes the types (transformSync, loader ts, CommonJS output). esbuild does NOT check types, and the typescript package
(tsc) is not installed, so a program with a type error still runs: only runtime behaviour is checked here, and answers
that depend on a type error are checked by structure only (test_batch5_proofs). Code esbuild cannot parse is shown as
SyntaxError; uncaught errors by their class name, as for JavaScript. Without node or esbuild the checks are skipped.
bash (Git lessons) / text / html / css exercises are not run (see curriculum.RUNNABLE_LANGUAGES); they are reported as checked
by structure only (batch-2 text exercises with a computable answer are proven in test_batch2_proofs). node and java must be installed for the JavaScript and Java checks; missing_tool() names a missing one so tests can skip.
"""
import base64
import itertools
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from app.component04_roadmap.curriculum import BLANK, RUNNABLE_LANGUAGES

HARNESS = r"""
import contextlib, io, json, sys
results = []
for source in json.load(sys.stdin):
    buffer, error = io.StringIO(), None
    try:
        code = compile(source, "<exercise>", "exec")
        with contextlib.redirect_stdout(buffer):
            exec(code, {"__name__": "__exercise__"})
    except BaseException as exc:
        error = type(exc).__name__
    results.append({"stdout": buffer.getvalue(), "error": error})
sys.__stdout__.write(json.dumps(results))
"""
TIME_LIMIT = 120


def _observed(stdout, error):
    text = stdout.strip()
    if error:
        return f"{text}\n{error}" if text else error
    return text


def run_python(sources):
    """[observed output] for each Python source, all run in one isolated child interpreter."""
    if not sources:
        return []
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run([sys.executable, "-I", "-c", HARNESS], input=json.dumps(sources), capture_output=True,
                              text=True, timeout=TIME_LIMIT, cwd=folder)
    if done.returncode != 0:
        raise RuntimeError(f"exercise harness failed: {done.stderr[-2000:]}")
    return [_observed(r["stdout"], r["error"]) for r in json.loads(done.stdout)]


def sql_statements(text):
    """The statements of an SQL text, in order. A statement ends at a ';' only where sqlite3.complete_statement says
    the text so far is complete, so a ';' inside a string literal or a comment never splits a statement."""
    out, start = [], 0
    for i, char in enumerate(text):
        if char == ";" and sqlite3.complete_statement(text[start:i + 1]):
            out.append(text[start:i + 1].strip())
            start = i + 1
    rest = text[start:].strip()
    if rest:
        out.append(rest)
    return out


def sql_is_script(ex):
    """True when the exercise's correct program has more than one statement (see the module docstring)."""
    if ex["type"] == "predict_output":
        reference = ex["code"]
    elif ex["type"] == "fill_blank":
        reference = ex["code"].replace(BLANK, ex["answers"][0])
    elif ex["type"] == "find_bug":
        reference = "\n".join(ex["lines"][:ex["answer"]] + [ex["fix"]] + ex["lines"][ex["answer"] + 1:])
    else:
        reference = "\n".join(ex["lines"])
    return len(sql_statements(reference)) > 1


def run_sql(setup, query, script=False):
    db = sqlite3.connect(":memory:")
    try:
        db.executescript(setup)
        if script:
            *before, last = sql_statements(query) or [""]
            for statement in before:
                db.execute(statement)
            rows = db.execute(last).fetchall()
        else:
            rows = db.execute(query).fetchall()
    except sqlite3.Error as exc:
        return f"sqlite error: {type(exc).__name__}: {exc}"
    finally:
        db.close()
    return "; ".join(", ".join("NULL" if v is None else str(v) for v in row) for row in rows)


TOOLS = {"javascript": ("node",), "java": ("java", "javac")}     # javac: the JDK compiler that the Java runner needs
JAVA_RUNNER = Path(__file__).resolve().parent / "JavaExerciseRunner.java"
JAVA_IMPORTS = "import java.util.*;\nimport java.util.function.*;\nimport java.util.stream.*;\n"
MODULE_MARK = "// file: "
MODULE_NAME = re.compile(r"(?:\./)?([A-Za-z0-9_-]+\.mjs)")
NODE_HARNESS = r"""
const fs = require('fs');
const { pathToFileURL } = require('url');
const [program, errorFile] = process.argv.slice(2);
const fail = (e) => {
  fs.writeFileSync(errorFile, String((e && e.constructor && e.constructor.name) || (e && e.name) || 'Error'));
  process.exit(0);
};
process.on('uncaughtException', fail);
process.on('unhandledRejection', fail);
if (program.endsWith('.mjs')) import(pathToFileURL(program).href).catch(fail);
else { try { require(program); } catch (e) { fail(e); } }
"""


FRONTEND_MODULES = Path(__file__).resolve().parents[3] / "frontend" / "node_modules"
JSX_PACKAGES = ("react", "react-dom", "esbuild")
JSX_HARNESS = r"""
const fs = require('fs');
const path = require('path');
const Module = require('module');
const [program, errorFile, modules] = process.argv.slice(2);
const fail = (e) => {
  fs.writeFileSync(errorFile, String((e && e.constructor && e.constructor.name) || (e && e.name) || 'Error'));
  process.exit(0);
};
process.on('uncaughtException', fail);
process.on('unhandledRejection', fail);
let code;
try {
  code = require(path.join(modules, 'esbuild')).transformSync(fs.readFileSync(program, 'utf8'),
    { loader: 'jsx', jsx: 'automatic', format: 'cjs', sourcefile: 'main.jsx', logLevel: 'silent' }).code;
} catch (e) {
  fs.writeFileSync(errorFile, 'SyntaxError');
  process.exit(0);
}
const main = new Module(program, null);
main.filename = program;
main.paths = [modules];
try { main._compile(code, program); } catch (e) { fail(e); }
"""
TS_PACKAGES = ("esbuild",)          # types are removed, never checked: the typescript package (tsc) is not used
TS_HARNESS = JSX_HARNESS.replace("loader: 'jsx', jsx: 'automatic', format: 'cjs', sourcefile: 'main.jsx'",
                                 "loader: 'ts', format: 'cjs', sourcefile: 'main.ts'")


def missing_tool(language):
    """The name of a program the language's checks need but that is not installed, or None."""
    if language == "shell":
        return None if bash_path() else "bash (GNU bash, for example Git for Windows or Linux)"
    if language in ("jsx", "typescript"):
        if shutil.which("node") is None:
            return "node"
        packages = JSX_PACKAGES if language == "jsx" else TS_PACKAGES
        absent = [p for p in packages if not (FRONTEND_MODULES / p / "package.json").exists()]
        return f"{', '.join(absent)} in frontend/node_modules (from the frontend's npm install)" if absent else None
    return next((tool for tool in TOOLS.get(language, ()) if shutil.which(tool) is None), None)


# ---------------------------------------------------------------------------------------------- shell (Linux lessons)
# Shell exercises run in GNU bash: Git for Windows (bash + GNU coreutils) on the C4 author's PC, real bash on Linux.
# Git Bash is NOT a Linux machine: LC_ALL=C and LANG=C make sort, uniq and grep behave the same as on Linux, and the
# exercises avoid output that depends on the system (full ls -l lines, dates, user names, sizes, colour). chmod has no
# effect on NTFS under Git Bash, so permission exercises are proven by calculation (test_batch2_proofs), not here.
# Safety: every program runs in its own new temporary folder, two levels deep (base/sandbox/work), with HOME inside it,
# no stdin, a time limit and a minimal environment; shell_safety_problems() rejects code that could reach outside it.
WSL_LAUNCHER = re.compile(r"[\\/]windows[\\/]system32[\\/]bash\.exe$", re.IGNORECASE)
SHELL_FORBIDDEN = (
    (re.compile(r"(?<![\w.$}\"'])/(?!dev/null\b)(?!bin/sh\b)[A-Za-z]"), "an absolute path (only /dev/null and #!/bin/sh allowed)"),
    (re.compile(r"~|\$HOME|\$\{HOME"), "the home folder"),
    (re.compile(r"\bsudo\b|\bsu\b|\bchown\b|\bdd\b|\bmkfs\b|\bshutdown\b|\breboot\b|\bkill\b"), "an admin or system command"),
    (re.compile(r"\brm\b"), "rm (exercises never delete files)"),
    (re.compile(r"\bcurl\b|\bwget\b|\bping\b|\bssh\b|\bnc\b|\bgit\b"), "a network or repository command"),
)


def bash_path():
    """GNU bash for the shell exercises, or None. The Windows WSL launcher (System32\\bash.exe) is refused: it is not
    the bash these exercises were verified with."""
    found = shutil.which("bash")
    return None if not found or WSL_LAUNCHER.search(found) else found


PRINTF_DATA = re.compile(r"printf '[^']*'")


def shell_safety_problems(text):
    """Reasons a shell program or setup is not safe to run in the sandbox ([] = safe). The text inside printf '...' is
    file content written into the sandbox (such as a log line 'GET /login'), not a path that is used, so it is not scanned."""
    text = PRINTF_DATA.sub("printf ''", text)
    problems = [why for pattern, why in SHELL_FORBIDDEN if pattern.search(text)]
    if text.count("..") > 1:                          # the working folder is two levels deep: one "cd .." stays inside
        problems.append("more than one '..'")
    return problems


def _run_shell_one(script):
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder) / "sandbox" / "work"
        work.mkdir(parents=True)
        env = {"PATH": os.environ.get("PATH", ""), "HOME": str(work.parent), "LC_ALL": "C", "LANG": "C",
               "TERM": "dumb"}
        for key in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP"):        # Windows needs these to start programs
            value = os.environ.get(key)
            if value:
                env[key] = value
        done = subprocess.run([bash_path(), "--noprofile", "--norc", "-c", script], cwd=work, env=env,
                              stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=TIME_LIMIT)
    return _clean(done.stdout)


def run_shell(setup, programs):
    """[observed output (stdout, stripped)] for each shell program, each run after `setup` in its own sandbox."""
    if not bash_path():
        raise RuntimeError("not verified: GNU bash not installed")
    scripts = [f"{setup}\n{body}" if setup else body for body in programs]
    for script in scripts:
        problems = shell_safety_problems(script)
        if problems:
            raise RuntimeError(f"unsafe shell exercise not run: {problems}")
    with ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(_run_shell_one, scripts))


def _clean(text):
    return text.replace("\r\n", "\n").strip()


def _run_node(files):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for name, source in files.items():
            (root / name).write_text(source, encoding="utf-8")
        (root / "harness.cjs").write_text(NODE_HARNESS, encoding="utf-8")
        main = "main.mjs" if "main.mjs" in files else "main.cjs"
        with open(root / "stdout.txt", "w+", encoding="utf-8") as out:
            subprocess.run(["node", "harness.cjs", str(root / main), str(root / "error.txt")], stdout=out,
                           stderr=subprocess.DEVNULL, cwd=folder, timeout=TIME_LIMIT)
            out.seek(0)
            stdout = out.read()
        error_file = root / "error.txt"
        error = error_file.read_text(encoding="utf-8") if error_file.exists() else None
    return _observed(_clean(stdout), error)


def run_javascript(programs):
    """[observed output] for each program ({file name: source}), each in its own node process (8 at a time)."""
    if missing_tool("javascript"):
        raise RuntimeError("not verified: node not installed")
    with ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(_run_node, programs))


def _run_jsx_one(source):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "main.jsx").write_text(source, encoding="utf-8")
        (root / "harness.cjs").write_text(JSX_HARNESS, encoding="utf-8")
        with open(root / "stdout.txt", "w+", encoding="utf-8") as out:
            subprocess.run(["node", "harness.cjs", str(root / "main.jsx"), str(root / "error.txt"), str(FRONTEND_MODULES)],
                           stdout=out, stderr=subprocess.DEVNULL, cwd=folder, timeout=TIME_LIMIT)
            out.seek(0)
            stdout = out.read()
        error_file = root / "error.txt"
        error = error_file.read_text(encoding="utf-8") if error_file.exists() else None
    return _observed(_clean(stdout), error)


def run_jsx(sources):
    """[observed output] for each JSX program, each in its own node process with the project's React (8 at a time)."""
    tool = missing_tool("jsx")
    if tool:
        raise RuntimeError(f"not verified: {tool} not installed")
    with ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(_run_jsx_one, sources))


def _run_ts_one(source):
    # node runs from the system temp folder (absolute paths), not from the program's own folder: esbuild's helper
    # process can outlive node for a moment when a program fails at once, and on Windows a folder that is a running
    # process's working directory cannot be deleted.
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "main.ts").write_text(source, encoding="utf-8")
        (root / "harness.cjs").write_text(TS_HARNESS, encoding="utf-8")
        with open(root / "stdout.txt", "w+", encoding="utf-8") as out:
            subprocess.run(["node", str(root / "harness.cjs"), str(root / "main.ts"), str(root / "error.txt"),
                            str(FRONTEND_MODULES)], stdout=out, stderr=subprocess.DEVNULL, cwd=tempfile.gettempdir(),
                           timeout=TIME_LIMIT)
            out.seek(0)
            stdout = out.read()
        error_file = root / "error.txt"
        error = error_file.read_text(encoding="utf-8") if error_file.exists() else None
    return _observed(_clean(stdout), error)


def run_typescript(sources):
    """[observed output] for each TypeScript program: types removed by esbuild (NOT checked), then run by node."""
    tool = missing_tool("typescript")
    if tool:
        raise RuntimeError(f"not verified: {tool} not installed")
    with ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(_run_ts_one, sources))


def run_java(sources):
    """[observed output] for each complete Java source (entry class Main), all run in one JVM."""
    if missing_tool("java"):
        raise RuntimeError("not verified: java not installed")
    if not sources:
        return []
    lines = "\n".join(base64.b64encode(s.encode("utf-8")).decode("ascii") for s in sources) + "\n"
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run(["java", str(JAVA_RUNNER)], input=lines, capture_output=True, text=True,
                              timeout=TIME_LIMIT * 3, cwd=folder)
    if done.returncode != 0:
        raise RuntimeError(f"java exercise runner failed: {done.stderr[-2000:]}")
    results = [base64.b64decode(x).decode("utf-8") for x in done.stdout.split()]
    if len(results) != len(sources):
        raise RuntimeError(f"java exercise runner returned {len(results)} results for {len(sources)} programs")
    return results


def js_program(ex, body):
    """{file name: source} for one JavaScript program of the exercise (see the module docstring)."""
    setup = ex.get("setup")
    if setup and setup.startswith(MODULE_MARK):
        found = MODULE_NAME.fullmatch(setup.splitlines()[0][len(MODULE_MARK):].strip())
        if not found:
            raise ValueError(f"{ex['id']}: module setup must start with '// file: ./name.mjs'")
        return {"main.mjs": body, found.group(1): setup}
    return {"main.cjs": f"{setup}\n{body}" if setup else body}


def java_source(ex, body):
    """A complete Java source for one program of the exercise (see the module docstring)."""
    if "static void main" in body:
        return f"{ex['setup']}\n{body}" if ex.get("setup") else body
    return (f"{JAVA_IMPORTS}{ex.get('setup', '')}\npublic class Main {{\n"
            f"    public static void main(String[] args) throws Exception {{\n{body}\n    }}\n}}\n")


def _python_source(ex, body):
    return f"{ex['setup']}\n{body}" if ex.get("setup") else body


def _compiles(source):
    try:
        compile(source, "<exercise>", "exec")
        return True
    except SyntaxError:
        return False


def is_runnable(ex):
    return ex["language"] in RUNNABLE_LANGUAGES


def verify(ex):
    """Problems found when running the exercise ([] = every answer checked by execution and correct)."""
    language, kind = ex["language"], ex["type"]
    if language not in RUNNABLE_LANGUAGES:
        return []
    problems = []
    if language == "sql":
        script = sql_is_script(ex)
        run_many = lambda queries: [run_sql(ex["setup"], q, script) for q in queries]
    elif language == "jsx":
        run_many = lambda bodies: run_jsx([_python_source(ex, b) for b in bodies])     # setup + "\n" + body
    elif language == "typescript":
        run_many = lambda bodies: run_typescript([_python_source(ex, b) for b in bodies])
    elif language == "javascript":
        run_many = lambda bodies: run_javascript([js_program(ex, b) for b in bodies])
    elif language == "java":
        run_many = lambda bodies: run_java([java_source(ex, b) for b in bodies])
    elif language == "shell":
        run_many = lambda bodies: run_shell(ex.get("setup"), bodies)
    else:
        run_many = lambda bodies: run_python([_python_source(ex, b) for b in bodies])
    run = lambda body: run_many([body])[0]
    if kind == "predict_output":
        got = run(ex["code"])
        if got != ex["options"][ex["answer"]]:
            problems.append(f"marked option {ex['options'][ex['answer']]!r} but the code gives {got!r}")
    elif kind == "fill_blank":
        variants = []
        for answer in ex["answers"]:
            variants.append(answer)
            if ex.get("ignore_case"):          # case-insensitive answers must still be right in any case
                variants += [answer.lower(), answer.upper()]
        outputs = run_many([ex["code"].replace(BLANK, v) for v in variants])
        for variant, got in zip(variants, outputs):
            if got != ex["expected_output"]:
                problems.append(f"accepted answer {variant!r} gives {got!r}, expected {ex['expected_output']!r}")
        blank = run(ex["code"])                 # the unfinished code must not already give the expected output
        if blank == ex["expected_output"]:
            problems.append("the code gives the expected output even with the blank left empty")
    elif kind == "find_bug":
        fixed = list(ex["lines"])
        fixed[ex["answer"]] = ex["fix"]
        original, repaired = run_many(["\n".join(ex["lines"]), "\n".join(fixed)])
        if original == ex["expected_output"]:
            problems.append("the buggy code already gives the expected output, so the marked line is not a bug")
        if repaired != ex["expected_output"]:
            problems.append(f"fixing the marked line gives {repaired!r}, expected {ex['expected_output']!r}")
    else:   # order_steps: the correct order works and no other order gives the same output
        others = [list(p) for p in itertools.permutations(ex["lines"]) if list(p) != ex["lines"]]
        bodies = ["\n".join(p) for p in [ex["lines"]] + others]
        if language == "python":               # orders that do not even compile cannot give the output
            bodies = [bodies[0]] + [b for b in bodies[1:] if _compiles(_python_source(ex, b))]
        outputs = run_many(bodies)
        if outputs[0] != ex["expected_output"]:
            problems.append(f"the correct order gives {outputs[0]!r}, expected {ex['expected_output']!r}")
        clashes = [b for b, got in zip(bodies[1:], outputs[1:]) if got == ex["expected_output"]]
        if clashes:
            problems.append(f"{len(clashes)} other order(s) also give the expected output, e.g. {clashes[0]!r}")
    return problems
