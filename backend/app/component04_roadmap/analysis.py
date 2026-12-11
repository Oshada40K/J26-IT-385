# Owner: Dewmi - Component 04.
"""Explainable C4 analysis built on c4_engine.py and the trained models in trained_models/.

c4_engine.py's feature code is shared with the training notebook and is not changed here. This module
reuses its feature builders (gap_frame, priority_frame, readiness_features, make_roadmap) and the
trained models, and adds the student-facing explanation layer:

1. Confidence-aware gap analysis   - severity from CV evidence only (c4_engine.cv_severity), trained gap
                                     model A for review flags, and "unverified" claimed skills (see _gap_status).
2. Multi-factor prioritisation     - transparent weighted sum using the weights learned in the notebook
                                     (c4_config.json "B"); the demand factor uses real O*NET flags.
3. Adaptive resources              - learning_resources.csv filtered to the student's entry stage or above,
                                     ranked by level, learning methods and the learner profile.
4. Adaptive roadmap                - prerequisite-ordered steps from make_roadmap, each placed at the student's
                                     own entry stage (entry_level, from evidence only) and grouped by it, with
                                     level-matched activities, projects and milestones; learner_profile adapts
                                     resource types, project difficulty and pace.
5. Career readiness score          - trained linear model C, shown term by term (intercept + coef x value).
"""
import math
import os
import threading
import warnings
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from . import cv_skill_map
from .c4_engine import (A_FEATURES, C_FEATURES, EVIDENCE, FIVE, GAP_TOLERANCE, LEVEL_MAX, STAGES, VERIFY_REASON,
                        VERIFY_TYPES, UNVERIFIED_PRIORITY_FACTOR, C4Engine, _clean, band_of, cv_severity, gap_message)
from .errors import ModelsUnavailable

INPUTS_DIR = Path(__file__).with_name("inputs")
MODELS_DIR = Path(os.getenv("C4_MODELS_DIR") or Path(__file__).with_name("trained_models"))   # override for tests only
REQUIRED_MODEL_FILES = ("c4_config.json", "A_gap.joblib", "C_readiness.joblib")   # severity now uses CV evidence only
SCHEMA_VERSION = "c4-analysis-1.0"
PREREQ_TARGET = 0.5            # c4_engine adds a prerequisite to the roadmap when CV proficiency < 0.5

# Form learning methods -> resource_type values in learning_resources.csv.
METHOD_RESOURCE_TYPES = {
    "online_courses": ["course", "certification"], "video_tutorials": ["video"], "reading": ["documentation"],
    # interactive_exercises -> course only: the dataset has no "interactive" type, its interactive lessons are typed
    # "course", and projects are long self-directed builds (not instant-feedback exercises). The lessons' own
    # interactive exercises answer this preference (learning._personalise).
    "hands_on_projects": ["project"], "interactive_exercises": ["course"],
    "instructor_led": ["course"], "group_learning": ["course"], "other": [],
}
RESOURCE_TYPE_LABELS = {"course": "online course", "certification": "certification course", "video": "video",
                        "documentation": "documentation", "project": "hands-on project", "mixed": "mixed format"}

FACTORS = {
    "f_gap_severity": ("proficiency_gap", "Proficiency gap",
                       "(required level - CV proficiency) / required level, capped at 1"),
    "f_demand_velocity": ("labour_market_demand", "Labour-market demand (O*NET)",
                          "average of the O*NET 31.0 Hot Technology and In Demand flags for this career and skill"),
    "f_skill_dependency": ("prerequisite_dependency", "Prerequisite dependency",
                           "share of the other gap skills that need this skill as a prerequisite"),
    "f_career_relevance": ("career_relevance", "Career relevance (O*NET)",
                           "O*NET-derived importance of the skill for the career"),
    "f_user_confidence_inverse": ("low_confidence", "Low self-confidence",
                                  "1 - normalised self-rating (1 if not studied, 0.5 if not rated)"),
}

READINESS_LABELS = {
    "coverage_ratio": ("Required skills within 90% of the needed level", "percent"),
    "weighted_proficiency_ratio": ("Importance-weighted proficiency in required skills", "percent"),
    "essential_coverage_ratio": ("Essential skills within 90% of the needed level", "percent"),
    "critical_gap_count": ("Skills with a large importance-weighted gap", "count"),
    "hot_technology_coverage": ("O*NET Hot Technologies within 90% of the needed level", "percent"),
    "hidden_weakness_count": ("Skills rated well below your CV evidence", "count"),
    "num_projects": ("Relevant projects", "count"),
    "num_certifications": ("Relevant certifications", "count"),
    "num_internships": ("Relevant internships", "count"),
    "academic_year": ("Academic year (not collected; training average used)", "number"),
}
READINESS_GROUPS = {
    "Skill evidence from your CV": ["coverage_ratio", "weighted_proficiency_ratio", "essential_coverage_ratio",
                                    "critical_gap_count", "hot_technology_coverage", "hidden_weakness_count"],
    "Practical experience": ["num_projects", "num_certifications", "num_internships"],
    "Not collected": ["academic_year"],
}

PROJECT_TEMPLATES = {
    "programming": "Write a small command-line application that applies {skill}. It should read a CSV file, process the data and write a summary report. Include unit tests and a README.",
    "web": "Build and deploy a small responsive web page or app that uses {skill}, such as a personal portfolio or task tracker.",
    "data": "Analyse a public dataset using {skill}. Clean the data, answer three questions and publish your findings in a short report or notebook.",
    "data_engineering": "Build a small pipeline with {skill} that extracts data from a public source, transforms it and loads it into a database on a schedule.",
    "ai": "Train and evaluate a simple model using {skill} on a public dataset, and explain its results and limitations in a short report.",
    "security": "Set up a safe practice lab and use {skill} to assess a deliberately vulnerable application. Document your findings and recommended fixes.",
    "infrastructure": "Deploy a sample application using {skill} and document each step so another person can repeat the setup.",
    "design": "Design a clickable prototype for a small app using {skill}, test it with two users and record what you would change.",
    "quality": "Write a test plan for a small open-source project and automate key test cases using {skill}.",
    "management": "Plan a small team project using {skill} practices: define the scope, timeline, risks and a progress report.",
    "general": "Complete a small practical task that applies {skill}, then write a one-page summary of what you built and learned.",
}
CATEGORY_FAMILY = {
    "Programming": "programming", "Tools": "programming", "Blockchain": "programming", "Web": "web",
    "Data Science": "data", "Data": "data", "GIS": "data", "Research": "data", "Health IT": "data",
    "Information Management": "data", "Data Engineering": "data_engineering", "AI": "ai", "Security": "security",
    "Infrastructure": "infrastructure", "Cloud": "infrastructure", "DevOps": "infrastructure",
    "Hardware": "infrastructure", "Support": "infrastructure", "Architecture": "infrastructure",
    "Design": "design", "Quality": "quality", "Management": "management", "Professional": "management",
}
STAGE_ACTIVITIES = {
    "Beginner": ["Learn the core concepts of {skill} with the first recommended resource.",
                 "Complete short practice exercises after each topic.",
                 "Write brief notes that summarise key terms and examples."],
    "Intermediate": ["Study intermediate {skill} topics and apply each one in a small exercise.",
                     "Rebuild an example from a resource without looking at the solution.",
                     "Ask a peer or mentor for feedback on your work."],
    "Advanced": ["Study advanced {skill} patterns and recommended practices.",
                 "Apply {skill} to a realistic end-to-end scenario.",
                 "Document your design decisions and trade-offs."],
}
VERIFY_ACTIVITIES = ["Build a small project, or earn a certificate, that shows you can use {skill}.",
                     "Add it to your CV and upload the updated CV in Component 01 so the evidence is counted."]
REVIEW_ACTIVITIES = ["Build a small piece of work that demonstrates {skill}.",
                     "Describe this work clearly in your CV or portfolio so the evidence is visible."]
REFRESHER_ACTIVITY = ("Refresher: your evidence shows you already know some {skill}, but you rated your confidence low. "
                      "Spend one short session reviewing what you have already done before starting new topics.")

# Adaptive placement: where each student starts in a skill comes from their own evidence, never from the
# skill's catalogue level or their self-rating.
STAGE_ORD = {s: i for i, s in enumerate(STAGES)}
PROJECT_LEVELS = {
    "Beginner": ("Guided exercise", "Follow a tutorial or worked example for the first version, then change one feature on your own."),
    "Intermediate": ("Small end-to-end project", "Build it yourself from start to finish, including setup, testing and a short README."),
    "Advanced": ("Realistic capstone", "Make it realistic: add error handling, automated tests and deployment or monitoring, "
                                       "and document your design trade-offs."),
}
# Resources in learning_resources.csv (mostly courses and certifications) that the C4 author reviewed as unsuitable for
# this skill catalogue. They are removed when the analyzer loads the resources, so no part of C4 (lesson courses, extra
# reading and videos, "More resources", the roadmap's resources) ever recommends them. Drafted with an AI assistant and
# reviewed by the C4 author.
EXCLUDED_RESOURCES = {
    "RS00511": "not in English (Portuguese)", "RS00512": "not in English (Portuguese)", "RS00513": "not in English (Portuguese)",
    "RS00520": "not in English (Portuguese)", "RS00565": "not in English (Portuguese)", "RS00521": "not in English (French)",
    "RS00567": "not in English (Spanish)",
    "RS00499": "teaches Swift, not general programming fundamentals", "RS00503": "teaches Kotlin, not general programming fundamentals",
    "RS00504": "teaches Kotlin, not general programming fundamentals", "RS00549": "a C++ cryptography course, not OOP",
    "RS00532": "the AngularJS framework, not core JavaScript", "RS00533": "the AngularJS framework, not core JavaScript",
    "RS00536": "mostly PHP and SQL, not a JavaScript course", "RS00537": "mostly PHP and SQL, not a JavaScript course",
    "RS00619": "React Native (mobile apps), not HTML and CSS", "RS00622": "mobile development, not HTML and CSS",
    "RS00568": "data-analytics foundations, not SQL", "RS00569": "data-analytics foundations, not SQL",
    "RS00559": "not in English (Portuguese)", "RS00560": "not in English (Portuguese)",
    "RS00561": "not in English (Indonesian)", "RS00562": "not in English (Indonesian)",
    "RS00563": "not in English (Indonesian)",
    "RS00564": "not in English (Spanish), and a cybersecurity certificate, not SQL",
    # Linux (SK015), reviewed for lesson batch 2
    "RS00602": "not in English (Spanish)", "RS00603": "not in English (Spanish)", "RS00606": "not in English (Spanish)",
    "RS00608": "not in English (Spanish)", "RS00613": "not in English (Spanish)",
    "RS00604": "not in English (Portuguese)", "RS00605": "not in English (Portuguese)", "RS00609": "not in English (Portuguese)",
    "RS00610": "not in English (Indonesian)", "RS00611": "not in English (Indonesian)", "RS00612": "not in English (Ukrainian)",
    "RS00607": "a cybersecurity certificate where Linux is only one part, not a Linux course",
    # Networking Fundamentals (SK026): career descriptions, not lessons
    "RS00206": "a career page about the network engineer role, not a networking lesson",
    "RS00207": "a career article about the network engineer role, not a networking lesson",
    "RS00208": "a career video about the network engineer role, not a networking lesson",
    # Lesson batch 3 (Docker SK030, REST API Design SK021, AWS SK028). One rule, the same as above: a resource is
    # excluded when the skill is only one part of a broader course or certificate (as RS00607), when it is tied to one
    # framework rather than the skill (as AngularJS), or when it is not a lesson (marketing, career or tracking pages).
    "RS00243": "the Docker product home page (marketing), not a lesson",
    "RS00250": "the Docker product home page (marketing, a second copy), not a lesson",
    "RS00698": "a network-automation course where Docker is only one part, not a Docker course",
    "RS00701": "a network-automation specialization where Docker is only one part, not a Docker course",
    "RS00702": "about Ansible and a LAMP / WordPress install, not Docker",
    "RS00704": "a back-end development capstone where Docker is only one part, not a Docker project",
    "RS00692": "a DevOps certificate where Docker is only one part, not a Docker course",
    "RS00693": "a DevOps certificate where Docker is only one part, not a Docker course",
    "RS00694": "a DevOps certificate where Docker is only one part, not a Docker course",
    "RS00695": "a DevOps certificate where Docker is only one part, not a Docker course",
    "RS00696": "a DevOps and software engineering certificate where Docker is only one part, not a Docker course",
    "RS00697": "a DevOps and software engineering certificate where Docker is only one part, not a Docker course",
    "RS00181": "an ASP.NET Core Web API tutorial, tied to one framework rather than REST API design",
    "RS00226": "an ad-tracking link to the AWS training landing page, not a lesson",
    "RS00672": "about Google Cloud for AWS professionals, not AWS",
    "RS00678": "a cloud product-management specialization where AWS is only one part, not an AWS course",
    "RS00679": "a project-management course where AWS is only one part, not an AWS project",
    # Lesson batch 4 (React SK018, CI/CD SK032, ETL and Data Pipelines SK047). The same rule, stated precisely: a
    # resource is excluded when the skill is only one part of a broader course or certificate, when it is about something
    # else, when it is not a lesson (marketing, career, tracking or listing pages), or when it is not in English. A tool
    # used to teach the skill itself is acceptable (for example GitHub Actions or Azure DevOps for CI/CD: RS00263 and
    # RS00726 are kept). A resource tied to an unrelated framework or platform (for example ASP.NET Core or React Native)
    # is excluded.
    "RS00156": "a video about prompt engineering, not React",
    "RS00624": "a full-stack JavaScript certificate where React is only one part, not a React course",
    "RS00625": "a front-end developer certificate where React is only one part, not a React course",
    "RS00626": "a front-end developer certificate where React is only one part, not a React course (a second copy)",
    "RS00627": "an Android developer certificate, not React",
    "RS00628": "an iOS developer certificate, not React",
    "RS00629": "not in English (Spanish)",
    "RS00630": "React Native (mobile apps), a separate framework rather than React for the web",
    "RS00631": "React Native (mobile apps), a separate framework rather than React for the web",
    "RS00632": "React Native (mobile apps), a separate framework rather than React for the web (a second copy)",
    "RS00267": "a CI/CD pipeline tied to ASP.NET Core, an unrelated framework, rather than CI/CD itself",
    "RS00717": "a DevOps engineering certificate where CI/CD is only one part, not a CI/CD course",
    "RS00718": "a DevOps engineering certificate where CI/CD is only one part, not a CI/CD course",
    "RS00719": "a DevOps engineering certificate where CI/CD is only one part, not a CI/CD course",
    "RS00720": "a DevOps engineering certificate where CI/CD is only one part, not a CI/CD course",
    "RS00721": "a DevOps and software engineering certificate where CI/CD is only one part, not a CI/CD course",
    "RS00722": "a DevOps and software engineering certificate where CI/CD is only one part, not a CI/CD course",
    "RS00723": "an introduction to DevOps where CI/CD is only one part, not a CI/CD course",
    "RS00725": "about operating and monitoring on AWS, not CI/CD",
    "RS00368": "a career video about the data engineer role, not a lesson on pipelines",
    "RS00372": "a listing page of articles, not a lesson",
    # Lesson batch 5 (TypeScript SK005, Kubernetes SK031), the same rule. Kept on purpose: the GKE courses RS00712-715
    # teach Kubernetes itself through one managed platform (acceptable, like GitHub Actions for CI/CD).
    "RS00039": "TypeScript settings of the Next.js framework, an unrelated framework, rather than TypeScript itself",
    "RS00040": "the TypeScript home page, not a lesson",
    "RS00255": "the Kubernetes home page, not a lesson",
    "RS00256": "the source code repository of Kubernetes itself, not a lesson or a learner project",
    "RS00258": "about Docker Swarm, a different orchestrator, not Kubernetes",
    "RS00705": "a Google Cloud DevOps engineer certificate where Kubernetes is only one part, not a Kubernetes course",
    "RS00706": "an IBM DevOps engineering certificate where Kubernetes is only one part, not a Kubernetes course",
    "RS00707": "an IBM DevOps engineering certificate where Kubernetes is only one part (a second copy)",
    "RS00708": "an IBM DevOps engineering certificate where Kubernetes is only one part (a third copy)",
    "RS00709": "an IBM DevOps engineering certificate where Kubernetes is only one part (a fourth copy)",
    "RS00710": "an IBM DevOps and software engineering certificate where Kubernetes is only one part",
    "RS00716": "a Google Cloud database engineer specialization, not Kubernetes",
    # Lesson batch 5b (Spring Boot SK022, Terraform SK033), the same rule. Kept on purpose: Terraform courses that use
    # Google Cloud (RS00728, RS00731, RS00732) teach Terraform itself; Terraform always manages some provider.
    "RS00184": "the Spring Boot project page on spring.io, a home page rather than a lesson",
    "RS00188": "the Spring Boot project page on spring.io, a home page rather than a lesson (a second copy)",
    "RS00648": "Spring Boot microservices that consume Google Cloud services, tied to an unrelated platform",
    "RS00649": "Spring Boot microservices that consume Google Cloud services, tied to an unrelated platform (a second copy)",
    "RS00650": "a microservices specialization where Spring Boot is one of three courses, not a Spring Boot course",
    "RS00269": "the specification of the HCL language in general, not a Terraform lesson",
    "RS00270": "the Terraform home page, not a lesson",
}

# Learner profile (see learner_profile): the system's resource-type order for each profile level. In
# recommend_resources the profile's first type gets 2 points and its second 1; a preferred type gets 1 more point
# (one weighted input). Ties go to this order, so a preference never beats the profile's first type.
PROFILE_TYPE_POINTS = {0: 2, 1: 1}
RESOURCE_PREFERENCE_POINT = 1
LEARNER_TYPE_ORDER = {
    "Novice": ["course", "video", "documentation", "project", "certification"],
    "Developing": ["course", "project", "video", "documentation", "certification"],
    "Experienced": ["project", "documentation", "certification", "course", "video"],
}
PROJECT_PROFILE_NOTES = {
    "Novice": "Work through it in small steps and ask a peer or mentor to review it.",
    "Developing": "",
    "Experienced": "",
}
PACE_NOTES = {
    "Novice": "Take it step by step: plan short, regular sessions and finish each activity before moving on. "
              "The hour estimates are a minimum, so allow extra time.",
    "Developing": "Follow the plan at your weekly hours and check each milestone before moving to the next skill.",
    "Experienced": "You can move quickly through topics you already know: skim familiar activities and spend most of "
                   "your time on the practical projects.",
}
PROFILE_RULE = ("Points: importance-weighted CV proficiency >= 60% = 2, >= 30% = 1; required skills within 90% of the "
                "needed level >= 50% = 1; projects >= 3 = 2, 1-2 = 1; internships >= 1 = 1; certifications >= 1 = 1 "
                "(maximum 7). Novice 0-2, Developing 3-4, Experienced 5-7.")

LIMITATIONS = [
    "The trained models (skill gap and readiness) were trained on synthetic data for 800 simulated students, "
    "as recorded in c4_config.json. They have not been validated with real students, so no accuracy is claimed.",
    "The readiness score summarises the available evidence for the selected career. It is not a probability of getting a job "
    "and it is not an assessment by an employer.",
    "Skill proficiency comes only from the evidence Component 01 found in your CV. Skills you have but did not describe in your CV are treated as missing.",
    "Self-reported confidence is used to flag possible over- or under-estimation and to rank priorities. It never increases your measured proficiency.",
    "Required levels and importance come from O*NET 31.0 and describe typical U.S. job requirements; local employers may differ.",
    "The labour-market demand factor uses O*NET Hot Technology and In Demand flags. The job_postings_monthly.csv trend file is synthetic, so it is not used for students.",
    "ESCO identifiers are empty in the current datasets, so ESCO data is not used.",
    "Study durations use fixed hour estimates per skill level (40, 60 and 80 hours to go from no proficiency to full proficiency) and your weekly hours. They are planning estimates only.",
    "Academic year is not collected in the form, so the readiness model uses the training average for it.",
    "Some CV skills are counted as the catalogue skill they are part of (for example Express.js as Node.js), only when "
    "your CV has no direct entry for that skill. This mapping was reviewed by the C4 author, not validated with employers.",
]
CV_SKILL_MAPPING_METHOD = (
    "CV skills that are not catalogue names use a reviewed table (cv_skill_map.py). A full match counts as CV evidence "
    "for its catalogue skill only when the CV has no direct entry for that skill (direct evidence wins); a related "
    "(partial) match is shown but never counted; other skills are listed as not covered.")

_load_lock = threading.Lock()


@contextmanager
def _numpy2_pickle_compat():
    """The models were saved with NumPy 2.x and scikit-learn 1.6.1; this backend pins NumPy 1.26 and
    scikit-learn 1.5.2 for Component 03. NumPy 2 pickles random generators in a format NumPy 1.26
    cannot rebuild. Only the unused training RNG state is affected; predictions were checked to be
    identical to a scikit-learn 1.6.1 / NumPy 2 environment. The patch is active only while loading."""
    import numpy.random._pickle as npk
    original_bit, original_gen = npk.__bit_generator_ctor, npk.__generator_ctor
    compatible = {}

    def bit_generator_ctor(name="MT19937"):
        if isinstance(name, np.random.BitGenerator):
            return name
        name = name.__name__ if isinstance(name, type) else name
        if name not in compatible:
            def setstate(self, state):
                self.state = state[0] if isinstance(state, tuple) else state
            compatible[name] = type(name, (npk.BitGenerators[name],), {"__setstate__": setstate})
        return compatible[name]()

    npk.__bit_generator_ctor = bit_generator_ctor
    npk.__generator_ctor = lambda name="MT19937", bit_generator_ctor=None: original_gen(name, npk.__bit_generator_ctor)
    try:
        yield
    finally:
        npk.__bit_generator_ctor, npk.__generator_ctor = original_bit, original_gen


def _lower_first(text):
    return text[:1].lower() + text[1:]


def _to_level(value):
    """0-1 proficiency -> Component 01 rubric level (0-5)."""
    return int(round(float(value) * LEVEL_MAX))


def _target_level(value):
    return int(math.ceil(float(value) * LEVEL_MAX - 1e-9))


def entry_stage_of(level):
    """Evidence level (0-5) -> the stage the student starts at: 0-1 Beginner, 2-3 Intermediate, 4-5 Advanced."""
    return "Beginner" if level <= 1 else "Intermediate" if level <= 3 else "Advanced"


def target_stage_of(level):
    """Target level (0-5) -> the stage the student must reach: <=2 Beginner, 3 Intermediate, >=4 Advanced."""
    return "Beginner" if level <= 2 else "Intermediate" if level == 3 else "Advanced"


def _plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


class C4Analyzer(C4Engine):
    def __init__(self, inputs_dir=INPUTS_DIR, models_dir=MODELS_DIR):
        super().__init__(str(inputs_dir), None)          # models are loaded lazily, see ensure_models
        self.res = self.res[~self.res.resource_id.isin(EXCLUDED_RESOURCES)].reset_index(drop=True)   # reviewed exclusions
        self.models_dir = Path(models_dir)
        self._models_ready = False                        # set only after every model file is loaded
        self.category = self.cat.set_index("skill_id").category.to_dict()
        r = self.req
        self.onet_flags = {(c, s): (int(h), int(d)) for c, s, h, d in zip(r.career_id, r.skill_id, r.hot_technology, r.in_demand)}

    # ------------------------------------------------------------------ CV skills that are not catalogue names
    def map_skill(self, name):
        """c4_engine.map_skill (exact name, ALIASES, fuzzy) plus the reviewed table in cv_skill_map, checked after the
        exact name and the aliases and before fuzzy matching. Returns (skill_id, method):
        full -> (skill_id, "mapped"); language -> (None, "language"); partial -> (None, "related");
        none or not in the table -> the c4_engine result."""
        sid, method = super().map_skill(name)
        if method in ("exact", "alias"):
            return sid, method
        decision = cv_skill_map.lookup(name)
        if decision is None or decision["type"] == cv_skill_map.NONE:
            return sid, method
        if decision["type"] == cv_skill_map.FULL:
            return decision["skill_id"], "mapped"
        return None, "language" if decision["type"] == cv_skill_map.LANGUAGE else "related"

    def cv_skill_levels(self, skills):
        """{skill_id: highest Component 01 level (0-5)} with the same rules as student_from_json: a direct entry (exact
        name, alias or fuzzy match) wins over mapped skills; related and language skills are not counted. Used by the
        form's "In your CV" (service.assessment_skills) and the proof check (service.cv_levels)."""
        direct, mapped, order = {}, {}, {}
        for skill in skills:
            sid, method = self.map_skill(skill["name"])
            if sid:
                levels = mapped if method == "mapped" else direct
                levels[sid] = max(levels.get(sid, 0.0), float(skill.get("level") or 0))
                order.setdefault(sid, None)                 # CV order, as before
        return {s: direct[s] if s in direct else mapped[s] for s in order}

    @staticmethod
    def _strongest(skills):
        """(proficiency 0-1, evidence strength) for one skill, computed as c4_engine.student_from_json does."""
        prof, evid = -1.0, 1
        for skill in skills:
            p = float(np.clip(float(skill.get("level", 0)) / LEVEL_MAX, 0, 1))
            if p >= prof:
                evid = EVIDENCE.get(str(skill.get("confidence", "")).lower(), 1)
            prof = max(prof, p)
        return prof, evid

    def student_from_json(self, c1, c3, form=None, target_career_id=None, rule=None, career_from_c3=False):
        """c4_engine.student_from_json, then the cv_skill_map rules (a no-op for CVs without table skills):
        1. Direct evidence wins: a mapped skill counts only when the CV has no direct entry for its catalogue skill;
           with several mapped skills and no direct entry the highest level counts. Each mapped entry gets "counted".
        2. Language skills feed the Programming Fundamentals rule: SK001 = highest programming-language level, low
           evidence, only when the CV does not list SK001 itself.
        3. Related (partial) skills get related_skill_id / related_skill_name and change no number."""
        st = super().student_from_json(c1, c3, form, target_career_id, rule, career_from_c3)
        skills, mapping = c1.get("skills", []), st["skill_mapping"]
        entries = list(zip(skills, mapping))               # one mapping entry per CV skill, then "(derived)"
        prof, evid = st["proficiencies"], st["evidence"]
        for sid in dict.fromkeys(m["skill_id"] for _, m in entries if m["method"] == "mapped"):
            direct = [s for s, m in entries if m["skill_id"] == sid and m["method"] != "mapped"]
            for _, m in entries:
                if m["skill_id"] == sid and m["method"] == "mapped":
                    m["counted"] = not direct
            if direct:
                prof[sid], evid[sid] = self._strongest(direct)
        languages = [s for s, m in entries if m["method"] == "language"]
        if languages and not any(m["skill_id"] == "SK001" for _, m in entries):
            prof["SK001"], evid["SK001"] = max(prof.get("SK001", 0.0), self._strongest(languages)[0]), 1
            if not any(m["c1_name"] == "(derived)" for m in mapping):
                mapping.append(dict(c1_name="(derived)", level=None, skill_id="SK001", skill_name=self.name["SK001"],
                                    method="derived from programming languages"))
        for _, m in entries:
            if m["method"] in ("language", "related"):
                related = cv_skill_map.lookup(m["c1_name"])["skill_id"]
                m.update(related_skill_id=related, related_skill_name=self.name[related])
        unmapped = [m["c1_name"] for m in mapping if m["method"] == "unmapped"]
        st["warnings"] = [(f"C1 skills not in the C4 catalogue: {unmapped}" if w.startswith("C1 skills not in") else w)
                          for w in st["warnings"] if unmapped or not w.startswith("C1 skills not in")]
        return st

    # ------------------------------------------------------------------ models
    def models_available(self):
        return all((self.models_dir / name).exists() for name in REQUIRED_MODEL_FILES)

    def ensure_models(self):
        # load_models sets cfg before the models, so cfg alone does not mean "loaded": a second request arriving
        # during loading (e.g. the analysis and the lesson plan at page load) must wait for the lock.
        if self._models_ready:
            return
        with _load_lock:
            if self._models_ready:
                return
            missing = [name for name in REQUIRED_MODEL_FILES if not (self.models_dir / name).exists()]
            if missing:
                raise ModelsUnavailable(f"Trained model files are missing from {self.models_dir.name}/: {', '.join(missing)}")
            try:
                from sklearn.exceptions import InconsistentVersionWarning
                with warnings.catch_warnings(), _numpy2_pickle_compat():
                    warnings.simplefilter("ignore", InconsistentVersionWarning)
                    self.load_models(str(self.models_dir))
            except Exception as exc:
                self.cfg, self.models = {}, {}
                raise ModelsUnavailable(f"The trained models could not be loaded: {exc}") from exc
            self._models_ready = True

    # ------------------------------------------------------------------ factor 2: real O*NET demand
    def priority_frame(self, g, st):
        pf = super().priority_frame(g, st)
        # job_postings_monthly.csv is synthetic, so the demand factor uses O*NET 31.0 flags instead.
        pf["f_demand_velocity"] = [sum(self.onet_flags.get((st["career_id"], s), (0, 0))) / 2 for s in pf.skill_id]
        return pf

    # ------------------------------------------------------------------ adaptive learner model
    def entry_level(self, st, skill_id):
        """Per-skill placement from the student's own evidence ONLY (CV level or usable proof, already merged into
        st["proficiencies"]). Self-ratings are never read here, so they can never raise the starting stage.
        Returns (evidence level 0-5, entry stage)."""
        level = _to_level(st["proficiencies"].get(skill_id, 0.0))
        return level, entry_stage_of(level)

    def learner_profile(self, g, activity):
        """Overall learner level for this career from CV evidence and practical experience (rule: PROFILE_RULE)."""
        rf = self.readiness_features(g, {**activity, "academic_year": 0})
        wpr, cov = float(rf["weighted_proficiency_ratio"]), float(rf["coverage_ratio"])
        projects, internships, certificates = (int(activity.get(k) or 0) for k in
                                               ("num_projects", "num_internships", "num_certifications"))
        parts = [
            (2 if wpr >= 0.6 else 1 if wpr >= 0.3 else 0,
             f"Your CV evidence reaches {wpr:.0%} of the skill levels this career needs (weighted by importance)"),
            (1 if cov >= 0.5 else 0, f"{cov:.0%} of the required skills are already within 90% of the needed level"),
            (2 if projects >= 3 else 1 if projects >= 1 else 0, f"You reported {_plural(projects, 'relevant project')}"),
            (1 if internships >= 1 else 0, f"You reported {_plural(internships, 'internship')}"),
            (1 if certificates >= 1 else 0, f"You reported {_plural(certificates, 'certification')}"),
        ]
        score = sum(p for p, _ in parts)
        level = "Experienced" if score >= 5 else "Developing" if score >= 3 else "Novice"
        return dict(level=level, score=score, max_score=7,
                    reasons=[f"{text} (+{_plural(p, 'point')})." for p, text in parts],
                    resource_type_order=LEARNER_TYPE_ORDER[level], pace_note=PACE_NOTES[level], rule=PROFILE_RULE)

    def project_for(self, skill_id, name, entry, target, profile):
        """Practical project matched to the entry stage. Experienced learners get one stage harder (never above the
        target stage); Novice learners get extra guidance. Returns (project stage, text)."""
        stage = entry
        if profile["level"] == "Experienced" and STAGE_ORD[entry] < STAGE_ORD[target]:
            stage = STAGES[STAGE_ORD[entry] + 1]
        label, extra = PROJECT_LEVELS[stage]
        task = PROJECT_TEMPLATES[CATEGORY_FAMILY.get(self.category.get(skill_id), "general")].format(skill=name)
        return stage, " ".join(t for t in (f"{label} ({stage}): {task}", extra, PROJECT_PROFILE_NOTES[profile["level"]]) if t)

    # ------------------------------------------------------------------ feature 3: adaptive resources
    def recommend_resources(self, skill_id, proficiency, resource_types, k=3, first_types=(), entry_stage=None, profile=None):
        """Level-matched resources. Resources BELOW the student's entry stage are never returned (no beginner lessons
        for an intermediate student). Ranking: first_types (verify path, in order) > level fit (entry stage, then the
        next stage up) > type score > learner-profile type order > free > rating.
        Type score = profile points (2 for the profile's first type, 1 for its second) + 1 if the student prefers the
        type, so the preference is one weighted input: it can lift a type above the profile's lower-ranked types, but
        a tie goes to the profile order, so it never beats the profile's first type (RESOURCE_PREFERENCE_POINT).
        At most two resources of the same type. Returns [] when nothing exists at or above the entry stage."""
        entry = entry_stage or entry_stage_of(_to_level(proficiency))
        r = self.res[(self.res.skill_id == skill_id) & (self.res.level.map(STAGE_ORD) >= STAGE_ORD[entry])]
        if r.empty:
            return []
        preferred = set(resource_types)
        type_order = (profile or {}).get("resource_type_order", [])
        first_rank = {t: i for i, t in enumerate(first_types)}
        profile_rank = {t: i for i, t in enumerate(type_order)}
        type_score = lambda t: PROFILE_TYPE_POINTS.get(profile_rank.get(t), 0) + RESOURCE_PREFERENCE_POINT * (t in preferred)
        ranked = sorted(r.itertuples(), key=lambda x: (
            first_rank.get(x.resource_type, len(first_rank)), STAGE_ORD[x.level] - STAGE_ORD[entry],
            -type_score(x.resource_type), profile_rank.get(x.resource_type, len(profile_rank)),
            -int(x.is_free), -(4.0 if np.isnan(x.rating) else float(x.rating)), x.resource_id))
        picks, per_type = [], {}
        for x in ranked:                                # at most two resources of the same type
            if per_type.get(x.resource_type, 0) < 2:
                picks.append(x)
                per_type[x.resource_type] = per_type.get(x.resource_type, 0) + 1
            if len(picks) == k:
                break
        out = []
        for x in picks:
            why = []
            label = RESOURCE_TYPE_LABELS.get(x.resource_type, x.resource_type)
            if x.resource_type in first_types:
                why.append("a project or certificate lets you verify this skill in your CV")
            else:
                if x.resource_type in type_order[:2]:
                    why.append(f"{label} suits your {profile['level'].lower()} learner profile")
                if x.resource_type in preferred:
                    why.append(f"{'it also' if why else 'it'} matches your preference for {label} learning")
            gap = STAGE_ORD[x.level] - STAGE_ORD[entry]
            why.append(f"{x.level.lower()} level " + ("matches your starting stage" if gap == 0 else
                                                      "is the next stage up from where you start" if gap == 1 else
                                                      "is a later stage for this skill"))
            if x.is_free:
                why.append("free to access")
            out.append(dict(resource_id=x.resource_id, title=x.title, type=x.resource_type, level=x.level,
                            duration_hours=None if np.isnan(x.duration_hours) else float(x.duration_hours),
                            rating=None if np.isnan(x.rating) else float(x.rating), is_free=bool(x.is_free),
                            provider=str(x.provider_type).replace("–", "-"), url=x.url, source=x.source,
                            why=why[0][0].upper() + "; ".join(why)[1:] + "."))
        return out

    def level_resource(self, skill_id, resource_type, stage, direction):
        """One dataset resource of this type for a lesson's extra content (learning.open_activity): the best one AT the
        topic's stage, else the nearest stage in `direction` ("up" or "down", never the other way; "at" = the stage
        only). Ranked free, then rating. Returns (resource dict, its level) or (None, None)."""
        r = self.res[(self.res.skill_id == skill_id) & (self.res.resource_type == resource_type)]
        want = STAGE_ORD[stage]
        stages = [want] + ([] if direction == "at" else list(range(want + 1, len(STAGES))) if direction == "up"
                           else list(range(want - 1, -1, -1)))
        for s in stages:
            rows = sorted(r[r.level.map(STAGE_ORD) == s].itertuples(), key=lambda x: (
                -int(x.is_free), -(4.0 if np.isnan(x.rating) else float(x.rating)), x.resource_id))
            if rows:
                x = rows[0]
                return dict(resource_id=x.resource_id, title=x.title, type=x.resource_type, level=x.level,
                            duration_hours=None if np.isnan(x.duration_hours) else float(x.duration_hours),
                            rating=None if np.isnan(x.rating) else float(x.rating), is_free=bool(x.is_free),
                            provider=str(x.provider_type).replace("–", "-"), url=x.url, source=x.source,
                            why=f"Chosen by the lesson's delivery rule: {x.level.lower()} level."), x.level
        return None, None

    # ------------------------------------------------------------------ feature 1: gap status
    def _gap_status(self, g, st=None):
        """CV evidence decides gaps; model A only adds review flags:
        unverified - rated 4-5/5 but CV level 0-1/5 (a claimed skill that needs evidence);
        gap    - CV gap > 0.05 below the O*NET required level; severity = cv_severity (confidence never lowers it);
        review - CV evidence meets the level but model A still flags the skill (for example a large
                 confidence/evidence mismatch), so the student should confirm it with practical work;
        met    - evidence meets the level and the model does not flag it."""
        X = g[A_FEATURES]
        g["gap_probability"] = self.models["A_gap"].predict_proba(X)[:, 1]
        flagged = g.gap_probability >= float(self.cfg["A"]["threshold"])
        g["severity"] = [cv_severity(d, imp) for d, imp in zip(g.competency_distance, g.importance)]
        below = g.severity != "none"                     # always a gap, whatever the model or confidence says
        claimed = np.array(self.claimed_mask(g, st or {}), dtype=bool)   # verified proof clears the claim
        g["status"] = np.where(claimed, "unverified", np.where(below, "gap", np.where(flagged, "review", "met")))
        g["is_deficient"] = (g.status != "met").astype(int)
        return g

    # ------------------------------------------------------------------ feature 5: readiness
    def _readiness(self, g, activity):
        cm = self.models["C_readiness"]
        model = cm["model"]
        coef = dict(zip(C_FEATURES, model.coef_))
        mean = dict(zip(C_FEATURES, cm["train_mean"]))
        rf = self.readiness_features(g, {**activity, "academic_year": 0})
        rf["academic_year"] = float(mean["academic_year"])
        intercept = float(model.intercept_)
        terms = {f: dict(feature=f, label=READINESS_LABELS[f][0], unit=READINESS_LABELS[f][1], value=float(rf[f]),
                         coefficient=float(coef[f]), points=float(coef[f] * rf[f])) for f in C_FEATURES}
        raw = intercept + sum(t["points"] for t in terms.values())
        score = float(np.clip(raw, 0, 100))

        def score_fn(features):                          # same linear model, academic year at its training mean
            features = {**features, "academic_year": float(mean["academic_year"])}
            return float(np.clip(intercept + sum(coef[f] * features[f] for f in C_FEATURES), 0, 100))
        potential = self.potential_readiness(g, {**activity, "academic_year": 0}, score, score_fn)
        groups = [dict(name=name, points=sum(terms[f]["points"] for f in fs), terms=[terms[f] for f in fs])
                  for name, fs in READINESS_GROUPS.items()]
        ranked = sorted((t for f, t in terms.items() if f != "academic_year"), key=lambda t: t["points"])
        helped = [_lower_first(t["label"]) for t in ranked[::-1] if t["points"] > 0.5][:2]
        held = [_lower_first(t["label"]) for t in ranked if t["points"] < -0.5][:2]
        summary = f"Your readiness score is {score:.0f}/100 ({band_of(score)})."
        if helped:
            summary += f" It is mainly supported by {' and '.join(helped)}."
        if held:
            summary += f" It is reduced by {' and '.join(held)}."
        return dict(score=round(score, 1), band=band_of(score), raw_score=raw, intercept=intercept, groups=groups, **potential,
                    summary=summary, bands=[{"band": "Not ready", "range": "0-39"}, {"band": "Developing", "range": "40-59"},
                                            {"band": "Nearly ready", "range": "60-79"}, {"band": "Job ready", "range": "80-100"}],
                    formula="score = intercept + sum(coefficient x value), limited to 0-100. Coefficients come from the "
                            "trained linear readiness model (c4_config.json 'C').")

    # ------------------------------------------------------------------ feature 4: roadmap
    def _placement_reason(self, st, sid, name, level, entry, target_stage, target_level, skipped, status, rating):
        source = st["evidence_source"].get(sid)
        shown = f"your proof ({source})" if source else "your CV"
        reason = (f"You start at {entry} because {shown} shows "
                  + (f"no evidence of {name} yet." if level == 0 else f"level {level}/5."))
        if skipped:
            reason += f" {' and '.join(skipped)} lessons are skipped."
        reason += (f" Your target is {target_stage} (level {target_level}/5)." if target_stage != entry
                   else f" You stay at {entry} level until you reach {target_level}/5.")
        if status == "unverified" and isinstance(rating, (int, float)):
            reason += f" You rated yourself {rating:g}/5, but self-ratings never raise your starting level."
        return reason

    def _roadmap(self, st, g, prio, ratings=None, profile=None):
        """Adaptive roadmap: make_roadmap gives the skills, prerequisite order and hours; each step is then placed
        at the student's own entry stage (entry_level) and grouped by it, not by the skill's catalogue level."""
        rows = {r.skill_id: r for r in g.itertuples()}
        types = st["preferences"].get("resource_types", [])
        ratings = ratings or {}
        profile = profile or self.learner_profile(g, st["activity"])
        base = self.make_roadmap(st, g, prio)
        ids = {s["skill_id"] for s in base}
        placed = {s["skill_id"]: self.entry_level(st, s["skill_id"]) for s in base}
        # Phase = entry stage, except that a prerequisite is pulled forward into the earliest phase of the skills
        # that build on it, so prerequisites still come first. make_roadmap's order is topological, so walking it
        # backwards visits every dependent before its prerequisites.
        phase, pulled_by = {}, {}
        for step in reversed(base):
            sid = step["skill_id"]
            dependents = [d for d in ids if sid in self.pre[d]]
            phase[sid] = min([STAGE_ORD[placed[sid][1]]] + [phase[d] for d in dependents])
            pulled_by[sid] = sorted(self.name[d] for d in dependents if phase[d] < STAGE_ORD[placed[sid][1]])
        steps = []
        for step in base:
            sid, name = step["skill_id"], step["skill_name"]
            current = float(st["proficiencies"].get(sid, 0.0))
            row = rows.get(sid)
            status = row.status if row is not None else "prerequisite"
            target = float(row.required_level) - GAP_TOLERANCE if row is not None else PREREQ_TARGET
            level, entry = placed[sid]
            target_level = max(_target_level(target), level)
            target_stage = target_stage_of(_target_level(target))
            if STAGE_ORD[target_stage] < STAGE_ORD[entry]:
                target_stage = entry
            skipped = STAGES[:STAGE_ORD[entry]]
            rating = ratings.get(sid)
            reason = {"gap": "Required for the career and below the required level",
                      "review": "Required for the career; your CV evidence meets the level but should be confirmed",
                      "unverified": VERIFY_REASON}.get(
                status, step["reason"][0].upper() + step["reason"][1:])
            template = {"review": REVIEW_ACTIVITIES, "unverified": VERIFY_ACTIVITIES}.get(status, STAGE_ACTIVITIES[entry])
            activities = [a.format(skill=name) for a in template]
            refresher = level >= 2 and isinstance(rating, (int, float)) and rating <= 2
            if refresher:
                activities.insert(0, REFRESHER_ACTIVITY.format(skill=name))
            project_level, project = self.project_for(sid, name, entry, target_stage, profile)
            placement = self._placement_reason(st, sid, name, level, entry, target_stage, target_level, skipped, status, rating)
            if pulled_by[sid]:
                placement += (f" It is placed in the {STAGES[phase[sid]]} part of your roadmap because "
                              f"{', '.join(pulled_by[sid])} {'builds' if len(pulled_by[sid]) == 1 else 'build'} on it.")
            resources = self.recommend_resources(sid, current, types, first_types=VERIFY_TYPES if status == "unverified" else (),
                                                 entry_stage=entry, profile=profile)
            milestones = [f"Reach Component 01 evidence level {target_level}/5 in {name} "
                          f"(currently {level}/5), confirmed by uploading your updated CV.",
                          "Complete the practical project and add it to your CV or portfolio.",
                          f"Rate your confidence in {name} as 4 (Confident) or higher in your next assessment."]
            steps.append(dict(step=step["step"], skill_id=sid, skill_name=name, stage=STAGES[phase[sid]], status=status,
                              reason=reason, prerequisites=step["prerequisites"], estimated_hours=step["estimated_hours"],
                              start_week=step["start_week"], end_week=step["end_week"],
                              current_level=level, target_level=target_level,
                              entry_stage=entry, target_stage=target_stage, skipped_stages=skipped,
                              placement_reason=placement, skill_level=self.level[sid], refresher=refresher,
                              activities=activities, project=project, project_level=project_level, milestones=milestones,
                              resources=resources,
                              resource_note=None if resources else
                              f"No {entry} resource in the dataset for {name}; use the practical project."))
        # Group by phase (entry stage), keeping make_roadmap's order inside each phase; then renumber and re-time.
        steps.sort(key=lambda s: (STAGE_ORD[s["stage"]], s["step"]))
        hours_pw = max(float(st["preferences"].get("weekly_study_hours", 6)), 1.0)
        week = 0.0
        for number, s in enumerate(steps, 1):
            start = week
            week += s["estimated_hours"] / hours_pw
            s.update(step=number, start_week=int(math.floor(start)) + 1, end_week=int(math.ceil(week - 1e-9)))
        stages = []
        for stage in STAGES:
            items = [s for s in steps if s["stage"] == stage]
            if not items:
                continue
            end = max(s["end_week"] for s in items)
            stages.append(dict(stage=stage, steps=items, start_week=min(s["start_week"] for s in items), end_week=end,
                               estimated_hours=round(sum(s["estimated_hours"] for s in items), 1),
                               milestone=f"By week {end}: reach the target evidence level in {len(items)} "
                                         f"{'skill' if len(items) == 1 else 'skills'} "
                                         f"({', '.join(s['skill_name'] for s in items)}) and complete "
                                         f"{len(items)} practical {'project' if len(items) == 1 else 'projects'}."))
        return dict(weekly_hours=hours_pw, total_steps=len(steps),
                    total_hours=round(sum(s["estimated_hours"] for s in steps), 1),
                    total_weeks=max((s["end_week"] for s in steps), default=0), stages=stages, learner_profile=profile)

    # ------------------------------------------------------------------ public entry point
    def analyze_assessment(self, c1, form, evidence=None, c3=None, c3_rule=None):
        """c1: {"candidate_id", "skills": [{"name", "level", "confidence"}]} (may be empty);
        form: the stored C4 form (c4_engine form_json format plus learning_methods);
        evidence: optional {skill_id: status} or {skill_id: {status, level, source, detail, evidence_id}}
        (service.evidence_summary). Never required: the roadmap is always built from CV evidence + the form.
        Usable proof raises proficiency to max(CV level, proof level) / 5; C4's own checks are capped at 3/5.
        c3 / c3_rule: the Component 03 result stored with the assessment (c3_json "top_jobs" shape) and the rule
        used then. form["career_id"] was selected from it, so C3's warnings (e.g. C3's #1 is outside C4) are
        reported; the career itself is never changed here. Omitted for legacy assessments."""
        self.ensure_models()
        st = self.student_from_json(c1, c3 or {}, form, form["career_id"], rule=c3_rule, career_from_c3=bool(c3))
        proof = {sid: (e if isinstance(e, dict) else {"status": e}) for sid, e in (evidence or {}).items()}
        # Lesson-only evidence (C4 tutor) is shown only when it is higher than the CV level; otherwise it adds nothing.
        proof = {sid: e for sid, e in proof.items() if not (e.get("tutor_only") and
                 (e.get("level") or 0) / LEVEL_MAX <= st["proficiencies"].get(sid, 0.0))}
        st["evidence_status"] = {sid: e.get("status", "none") for sid, e in proof.items()}
        st["verified_skills"] = [s for s, v in st["evidence_status"].items() if v == "verified"]
        st["evidence_source"] = {}
        for sid, e in proof.items():                     # proof may raise proficiency, never lower it
            level = e.get("level")
            if level is not None and sid in self.name and level / LEVEL_MAX > st["proficiencies"].get(sid, 0.0):
                st["proficiencies"][sid] = level / LEVEL_MAX
                st["evidence"][sid] = max(st["evidence"].get(sid, 0), 1)      # counts as low-strength evidence
                st["evidence_source"][sid] = e.get("source")
        methods = (form.get("preferences") or {}).get("learning_methods") or []
        st["preferences"]["resource_types"] = list(dict.fromkeys(t for m in methods for t in METHOD_RESOURCE_TYPES.get(m, [])))
        ratings = {c["skill_id"]: c.get("rating") for c in form.get("confidence", [])}

        g = self._gap_status(self.gap_frame(st), st)
        gaps = g[g.is_deficient == 1]
        weights = self.cfg["B"]["weights"]
        priorities = []
        if len(gaps):
            pf = self.priority_frame(gaps, st)
            status = g.set_index("skill_id").status.to_dict()
            pf["base_priority_score"] = sum(pf[f] * weights[f] for f in FIVE)
            pf["adjustment_factor"] = [UNVERIFIED_PRIORITY_FACTOR if status[s] == "unverified" else 1.0 for s in pf.skill_id]
            pf["priority_score"] = pf.base_priority_score * pf.adjustment_factor
            pf = pf.sort_values(["priority_score", "skill_name"], ascending=[False, True])   # re-rank after the factor
            for rank, r in enumerate(pf.to_dict("records"), 1):
                factors = [dict(key=FACTORS[f][0], label=FACTORS[f][1], definition=FACTORS[f][2], value=float(r[f]),
                                weight=float(weights[f]), points=float(r[f] * weights[f])) for f in FIVE]
                top = [_lower_first(x["label"]) for x in sorted(factors, key=lambda x: -x["points"])[:2]]
                priorities.append(dict(rank=rank, skill_id=r["skill_id"], skill_name=r["skill_name"],
                                       status=status[r["skill_id"]], priority_score=float(r["priority_score"]),
                                       base_priority_score=float(r["base_priority_score"]),
                                       adjustment_factor=float(r["adjustment_factor"]),
                                       factors=factors, why=f"Ranked by {top[0]} and {top[1]}." + (
                                           " Lowered because you may already know this claimed skill."
                                           if status[r["skill_id"]] == "unverified" else "")))
        prio = {p["skill_id"]: p["priority_score"] for p in priorities}
        rank_of = {p["skill_id"]: p["rank"] for p in priorities}

        evidence = {m["skill_id"]: m for m in st["skill_mapping"] if m["skill_id"] and m.get("counted", True)}
        evidence_label = {1: "low", 2: "medium", 3: "high"}
        matched_from, related_in_cv = {}, {}                # cv_skill_map: counted full matches, related skills
        for m in sorted(st["skill_mapping"], key=lambda m: -float(m["level"] or 0)):
            if m.get("counted"):
                matched_from.setdefault(m["skill_id"], []).append(m["c1_name"])
            elif m["method"] == "related":
                related_in_cv.setdefault(m["related_skill_id"], []).append(m["c1_name"])
        skills = []
        for r in g.itertuples():
            rating = ratings.get(r.skill_id, "not_asked")
            notes = []
            if r.overconfidence_flag and r.status != "unverified":     # unverified skills explain this in "message"
                notes.append("Your self-rating is higher than the evidence in your CV. Self-ratings are not counted as "
                             "proficiency, so show this skill in a project or certification and add it to your CV.")
            if r.hidden_weakness_flag:
                notes.append("Your CV evidence is stronger than your self-rating. You may be underestimating this skill.")
            if r.not_studied:
                notes.append("You reported that you have not studied this skill.")
            if rating == "not_asked":
                notes.append("No self-rating was collected for this skill.")
            source = evidence.get(r.skill_id)
            skills.append(dict(
                skill_id=r.skill_id, skill_name=r.skill_name, category=self.category.get(r.skill_id),
                skill_level=r.skill_level, is_essential=bool(r.is_essential), importance=r.importance,
                hot_technology=bool(self.onet_flags.get((st["career_id"], r.skill_id), (0, 0))[0]),
                in_demand=bool(self.onet_flags.get((st["career_id"], r.skill_id), (0, 0))[1]),
                required_proficiency=r.required_level, required_level=_target_level(r.required_level - GAP_TOLERANCE),
                current_proficiency=r.current_proficiency, current_level=_to_level(r.current_proficiency),
                evidence_source=st["evidence_source"].get(r.skill_id) or (
                    "derived from your programming languages" if source and source["c1_name"] == "(derived)"
                    else "CV" if source else "none"),
                evidence_strength=evidence_label.get(st["evidence"].get(r.skill_id)),
                matched_from=matched_from.get(r.skill_id, []), related_in_cv=related_in_cv.get(r.skill_id, []),
                self_rating=None if rating == "not_asked" else rating, not_studied=bool(r.not_studied),
                status=r.status, severity=r.severity, gap_probability=r.gap_probability,
                message=("Your CV evidence meets the level, but confirm it with practical work." if r.status == "review"
                         else gap_message("ok" if r.status == "met" else r.status, r.confidence_norm,
                                          r.current_proficiency, r.required_level)),
                overconfident=bool(r.overconfidence_flag), underconfident=bool(r.hidden_weakness_flag),
                priority_rank=rank_of.get(r.skill_id), notes=notes,
                evidence_status=st["evidence_status"].get(r.skill_id, "none"),
                evidence_level=proof.get(r.skill_id, {}).get("level"),
                evidence_detail=proof.get(r.skill_id, {}).get("detail"),
                evidence_id=proof.get(r.skill_id, {}).get("evidence_id")))
        order = {"unverified": 0, "gap": 0, "review": 1, "met": 2}
        skills.sort(key=lambda s: (order[s["status"]], s["priority_rank"] or 999, s["skill_name"]))

        profile = self.learner_profile(g, st["activity"])
        unmapped = [m["c1_name"] for m in st["skill_mapping"] if m["method"] == "unmapped"]
        related = [dict(name=m["c1_name"], skill_id=m["related_skill_id"], skill_name=m["related_skill_name"])
                   for m in st["skill_mapping"] if m["method"] == "related"]
        warnings_ = [w for w in st["warnings"] if not w.startswith("C1 skills not in")]
        if not c1.get("skills"):
            warnings_.append("No CV skills were found for this assessment, so every required skill is treated as missing. "
                             "Upload your CV in Component 01 for a personalised analysis.")
        out = dict(
            schema_version=SCHEMA_VERSION, generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            candidate_id=st["candidate_id"],
            target_career=dict(career_id=st["career_id"], career_name=self.career_name[st["career_id"]]),
            inputs=dict(cv_skills_found=len(c1.get("skills", [])), cv_skills_matched=len({m["skill_id"] for m in st["skill_mapping"] if m["skill_id"]}),
                        cv_skills_not_in_catalogue=unmapped, cv_skills_related=related, self_ratings=len(ratings),
                        weekly_study_hours=st["preferences"].get("weekly_study_hours"), learning_methods=methods,
                        activity={k: st["activity"][k] for k in ("num_projects", "num_certifications", "num_internships")}),
            readiness=self._readiness(g, st["activity"]),
            skill_gaps=dict(summary=dict(required=len(skills), met=sum(s["status"] == "met" for s in skills),
                                         review=sum(s["status"] == "review" for s in skills),
                                         gaps=sum(s["status"] == "gap" for s in skills),
                                         unverified=sum(s["status"] == "unverified" for s in skills),
                                         critical=sum(s["severity"] == "critical" for s in skills)),
                            skills=skills),
            priorities=priorities,
            learner_profile=profile,
            roadmap=self._roadmap(st, g, prio, ratings, profile),
            method=dict(
                gap_analysis="Each O*NET requirement is compared with your CV proficiency (Component 01 level / 5). "
                             "It is a gap when the proficiency is more than 0.05 below the O*NET required level. Severity uses CV "
                             "evidence only: gap x (0.5 + 0.5 x importance), critical from 0.25, otherwise moderate; self-ratings "
                             "never make a gap smaller. A skill rated 4-5/5 with CV level 0-1/5 is shown as claimed but not verified. "
                             "When the evidence meets the level but the trained gap model "
                             f"(probability >= {float(self.cfg['A']['threshold']):.2f}) still flags it, it is marked for review.",
                cv_skill_mapping=CV_SKILL_MAPPING_METHOD,
                priority_formula="priority = " + " + ".join(f"{weights[f]:.4f} x {_lower_first(FACTORS[f][1])}" for f in FIVE)
                                 + f"; claimed but unverified skills x {UNVERIFIED_PRIORITY_FACTOR}",
                priority_factors=[dict(key=FACTORS[f][0], label=FACTORS[f][1], definition=FACTORS[f][2], weight=weights[f]) for f in FIVE],
                priority_weights_source="Weights learned in the C4 training notebook (c4_config.json 'B') and used as a transparent weighted sum.",
                resource_ranking="Resources below your starting stage for a skill are never shown. For a claimed but unverified "
                                 "skill, projects and certificates that can verify it come first. Then resources at your starting "
                                 "stage come first, then the next stage up. Within a level, each resource type gets points from "
                                 "your learner profile (2 for its first type, 1 for its second) plus 1 if it matches one of your "
                                 "learning methods; ties go to the profile's type order, then free access and rating (when "
                                 "available). At most two resources of the same type are shown. If the dataset has nothing at or "
                                 "above your starting stage, the practical project is recommended instead.",
                roadmap_ordering="Skills are ordered so that prerequisites come first, then by your starting stage (Beginner, "
                                 "Intermediate, Advanced) and by priority. Missing prerequisites with CV proficiency below 0.5 "
                                 "are added automatically.",
                adaptive_placement="Each skill starts at the stage your own evidence shows (CV level or usable proof): level 0-1 "
                                   "Beginner, 2-3 Intermediate, 4-5 Advanced. Earlier stages are skipped. The target stage comes "
                                   "from the required level (2/5 or less Beginner, 3/5 Intermediate, 4/5 or more Advanced). "
                                   "Self-ratings never raise your starting stage; a low self-rating with level 2/5 or more adds a "
                                   "short refresher.",
                learning_coach="The learning coach teaches the roadmap skills that have lessons. Quiz scores of 80% or more "
                               "master a topic; 50-79% gives targeted practice; lower scores re-teach the topic step by step, and "
                               "repeated low scores go back to the prerequisite. Fully mastered stages count as C4 evidence up to "
                               "level 3/5 (source 'C4 lessons and quizzes'), only when higher than your CV or proof, and the "
                               "roadmap and readiness are recalculated with the same method and weights.",
                learner_profile=PROFILE_RULE + " The profile sets the resource-type order (its first two types count most; "
                                               "each of your learning methods adds one point to its type, and ties go to the "
                                               "profile order), sets project difficulty and gives a pace note.",
                data_sources=["O*NET 31.0 occupation requirements, Hot Technology and In Demand flags (occupation_skill_requirements.csv)",
                              "C4 skills catalogue and prerequisite graph (skills_catalog.csv, skill_prerequisites.csv)",
                              "Learning resources from roadmap.sh and the Coursera dataset on Kaggle (learning_resources.csv)",
                              "Component 01 CV skill assessment and your C4 assessment answers"],
                limitations=LIMITATIONS),
            model_info=dict(versions=self.cfg.get("versions", {}), gap_model=self.cfg["A"]["model"],
                            readiness_model=self.cfg["C"]["model"]),
            warnings=warnings_,
        )
        return _clean(out)
