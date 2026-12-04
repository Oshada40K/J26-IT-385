# Owner: Dewmi - Component 04.
"""CV skills from Component 01 that are not C4 catalogue names, and how C4 counts them.

Component 01 outputs names from its own vocabulary (component01_skill/data/technical_skills.json). 42 of them already
match the C4 catalogue by name or by c4_engine.ALIASES; the 25 below did not. Each has one reviewed decision:

  full      the CV skill is the catalogue skill or a clear part of it. It counts as CV evidence for that skill, but
            only when the CV has NO direct entry for the skill (exact name or existing alias): direct evidence wins,
            even when the mapped level is higher. With several mapped skills and no direct entry, the highest counts.
  language  a programming language that is not in the catalogue. It feeds the existing Programming Fundamentals rule
            (SK001 = highest programming-language level, low evidence, only when the CV does not list SK001 itself).
  partial   related, but it does not prove the catalogue skill. Shown as supporting evidence only: it never sets a
            level, never closes a gap, never counts as "in your CV" and never verifies a proof.
  none      no honest catalogue skill. It stays in "CV skills not covered".

Matching ignores case, spaces, dots, hyphens and underscores ("Express.js" = "expressjs" = "Express JS"). The table is
used only after the exact name and c4_engine.ALIASES, and before fuzzy matching (C4Analyzer.map_skill).
Sources: the decisions follow the O*NET tool examples where they exist (inputs/_onet_tool_to_skill_mapping.csv:
Postman and GraphQL -> REST API Design, JUnit and Selenium -> Test Automation, Go/Ruby/Swift -> Programming
Fundamentals) and were reviewed by the C4 author.
"""
import re

FULL, LANGUAGE, PARTIAL, NONE = "full", "language", "partial", "none"

# (Component 01 name, other spellings, decision, catalogue skill_id, reason)
CV_SKILL_DECISIONS = [
    ("Express.js", ("Express",), FULL, "SK020",
     "Express is a Node.js web framework: Express code is server-side Node.js code."),
    ("REST APIs", ("RESTful APIs", "REST endpoints"), FULL, "SK021",
     "Implementing REST API endpoints is the skill itself (the plural of the existing 'rest api' alias)."),
    ("Responsive design", ("responsive UI", "responsive interfaces", "responsive dashboard"), FULL, "SK017",
     "Responsive layouts are built with CSS (media queries, flexbox, grid)."),
    ("Next.js", (), FULL, "SK018",
     "Next.js is a React framework: every Next.js page is a React component."),
    ("Pytest", (), FULL, "SK051",
     "A unit-test automation framework, like JUnit (an O*NET Test Automation example)."),
    ("Jest", (), FULL, "SK051",
     "A unit-test automation framework, like JUnit (an O*NET Test Automation example)."),
    ("Cypress", (), FULL, "SK051",
     "Browser test automation, the same category as Selenium (an O*NET Test Automation example)."),
    ("Playwright", (), FULL, "SK051",
     "Browser test automation, the same category as Selenium (an O*NET Test Automation example)."),
    ("Manual testing", ("manual tests",), FULL, "SK050",
     "Executing tests and reporting defects is a core part of software testing fundamentals."),
    ("Regression testing", ("regression tests",), FULL, "SK050",
     "Regression testing is a core part of software testing fundamentals."),
    ("Test case design", ("test cases",), FULL, "SK050",
     "Designing test cases is a core part of software testing fundamentals."),
    ("Go", ("Golang",), LANGUAGE, "SK001", "A programming language (O*NET lists Go under Programming Fundamentals)."),
    ("Ruby", (), LANGUAGE, "SK001", "A programming language (O*NET lists Ruby under Programming Fundamentals)."),
    ("Swift", (), LANGUAGE, "SK001", "A programming language (O*NET lists Swift under Programming Fundamentals)."),
    ("Rust", (), LANGUAGE, "SK001", "A programming language."),
    ("Dart", (), LANGUAGE, "SK001", "A programming language."),
    ("Postman", (), PARTIAL, "SK021",
     "A tool for calling and testing APIs; using it does not show that you can design them."),
    ("GraphQL", (), PARTIAL, "SK021",
     "API design, but a different style from REST."),
    ("Vue", ("Vue.js",), PARTIAL, "SK004",
     "Vue code is JavaScript, but a framework level does not prove the language level."),
    ("Flask", (), PARTIAL, "SK002",
     "Flask code is Python, but a framework level does not prove the language level."),
    ("FastAPI", (), PARTIAL, "SK002",
     "FastAPI code is Python, but a framework level does not prove the language level."),
    ("VS Code", ("Visual Studio Code",), NONE, None, "An editor; it proves no catalogue skill."),
    ("Redis", (), NONE, None, "A key-value store; not MongoDB, and the catalogue has no caching skill."),
    ("Firebase", (), NONE, None, "A backend-as-a-service; no catalogue skill fits honestly."),
    ("Flutter", (), NONE, None, "A Dart mobile framework; the catalogue has no mobile or Dart skill."),
]


def compact(name):
    """Lower case without spaces, dots, hyphens or underscores: 'Express.js' -> 'expressjs'."""
    return re.sub(r"[\s._-]+", "", str(name).lower())


DECISIONS = {}
for _name, _spellings, _kind, _sid, _reason in CV_SKILL_DECISIONS:
    for _spelling in (_name,) + _spellings:
        DECISIONS[compact(_spelling)] = dict(cv_skill=_name, type=_kind, skill_id=_sid, reason=_reason)


def lookup(name):
    """The decision for a CV skill name, or None when the table has no entry for it."""
    return DECISIONS.get(compact(name))
