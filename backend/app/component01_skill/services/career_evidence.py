"""Career evidence from a CV: job titles held and knowledge areas studied (O*NET 30.0).

Added for Component 03's experience-based matching. Many non-IT CVs (e.g. a doctor's) name no
software tools at all, so the technical-skill extractor finds nothing. This module reads the SAME
CV text and records, separately from the skills (which are unchanged):

  occupations      O*NET occupations whose title or a specific alternate title appears in the CV
                   ("Consultant Obstetrician and Gynaecologist" -> Obstetricians and Gynecologists),
                   weighted by the section it appears in (work experience and profile count most,
                   referees and publications barely count)
  knowledge_areas  O*NET knowledge areas (e.g. Medicine and Dentistry) named by explicit terms

Only explicit text matches are used, nothing is inferred from a person's name or demographics,
and every match keeps the CV sentence it came from so it can be checked.
"""
import json
import re
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).parents[1] / "data" / "onet_titles.json"
METHOD = "onet_title_and_knowledge_match_v1"
MAX_WORDS = 7
MAX_OCCUPATIONS = 15
MAX_EVIDENCE = 3
MIN_WEIGHT = 0.5          # a single mention outside work, profile or skills is not enough

GENERIC_WORDS = {
    "consultant", "officer", "registrar", "manager", "assistant", "specialist", "analyst", "director", "engineer",
    "teacher", "technician", "worker", "associate", "coordinator", "supervisor", "clerk", "agent", "representative",
    "administrator", "operator", "instructor", "lecturer", "professor", "researcher", "member", "fellow", "resident",
    "intern", "trainee", "volunteer", "owner", "president", "partner", "head", "lead", "chief", "senior", "junior",
    "staff", "advisor", "adviser", "executive", "secretary", "aide", "helper", "laborer", "trainer", "tutor",
    "expert", "scientist", "designer", "developer", "programmer", "writer", "editor", "planner", "inspector",
    "investigator", "examiner", "counselor", "therapist", "nurse", "doctor", "physician", "surgeon", "medical",
    "general", "house", "the", "and", "of", "for", "in", "a", "an", "practitioner", "professional", "service",
    "services", "support", "team", "unit", "department", "office", "health", "care", "research", "education",
}

# A one-word title only counts when it is clearly an occupation noun ("gynecologist",
# "electrician", "pharmacist"), never an everyday word that O*NET also lists ("player", "server", "model").
OCCUPATION_SUFFIXES = ("ist", "ician", "ian", "eon", "wright", "smith", "ographer", "ologer", "iatrist")
EVERYDAY_WORDS = {"guardian", "librarian", "civilian", "christian", "comedian", "italian", "median", "veteran", "artist",
                  "list", "twist", "assist", "exist", "insist", "persist", "consist", "resist", "wrist", "mist", "fist"}


def occupational_word(word):
    return (len(word) >= 7 and word not in GENERIC_WORDS and word not in EVERYDAY_WORDS
            and word.endswith(OCCUPATION_SUFFIXES))


# Section weights: where a title appears says how strongly it describes the person's own work.
SECTION_WEIGHT = {"experience": 1.0, "summary": 1.0, "skills": 0.8, "projects": 0.8, "certifications": 0.5,
                  "education": 0.5, "other": 0.3, "low": 0.1}
LOW_HEADINGS = re.compile(r"^\s*(?:referees?|references?|publications?|conference(?: presentations?)?|"
                          r"membership(?: of professional bodies)?|awards?(?: and honou?rs)?|personal information)\s*:?\s*$", re.I)
SECTION_HEADINGS = {
    "experience": re.compile(r"^\s*(?:work |professional )?experience|employment(?: history)?\s*:?\s*$", re.I),
    "summary": re.compile(r"^\s*(?:profile|summary|professional summary|about me|career objectives?|objective)\s*:?\s*$", re.I),
    "education": re.compile(r"^\s*(?:education(?:al)?(?: qualifications?)?|academic qualifications?|qualifications?)\s*:?\s*$", re.I),
    "certifications": re.compile(r"^\s*(?:certifications?|certificates|courses|(?:specialized |specialised )?training|professional qualifications?)\s*:?\s*$", re.I),
    "skills": re.compile(r"^\s*(?:skills|technical skills|core competencies|key skills)\s*:?\s*$", re.I),
}

# British -> American spellings used by O*NET, applied to both titles and CV text.
SPELLING = [("gynaecolog", "gynecolog"), ("paediatr", "pediatr"), ("anaesthe", "anesthe"), ("orthopaedic", "orthopedic"),
            ("haematolog", "hematolog"), ("oesophag", "esophag"), ("oncologic", "oncolog"), ("centre", "center"),
            ("programme", "program"), ("labour", "labor"), ("organis", "organiz"), ("analys", "analyz"),
            ("counsell", "counsel"), ("practise", "practice"), ("licence", "license"), ("defence", "defense"),
            ("behaviour", "behavior"), ("colour", "color"), ("tyre", "tire"), ("aluminium", "aluminum")]

# Explicit terms for O*NET knowledge areas (the area names themselves also count).
KNOWLEDGE_TERMS = {
    "Medicine and Dentistry": ["medicine", "medical", "surgery", "surgical", "clinical", "physician", "obstetric", "gynecolog",
                               "pediatric", "m.b.,b.s", "mbbs", "md ", "residency", "hysterectomy", "laparoscop", "dentist",
                               "dental", "patient", "diagnos", "anesthe", "cardiolog", "oncolog", "patholog"],
    "Biology": ["biology", "microbiolog", "genetic", "physiolog", "anatomy", "zoology", "botany", "biochem", "infection"],
    "Therapy and Counseling": ["counsel", "therapy", "rehabilitat", "physiotherap"],
    "Psychology": ["psycholog", "mental health", "behavior"],
    "Education and Training": ["teaching", "lecturer", "curriculum", "tutor", "training of", "taught"],
    "Engineering and Technology": ["engineering", "mechanical", "civil engineer", "electrical", "structural", "autocad"],
    "Computers and Electronics": ["software", "programming", "computer", "python", "java", "database", "network"],
    "Mathematics": ["mathemat", "statistic", "calculus", "algebra"],
    "Chemistry": ["chemistry", "chemical", "pharmac"],
    "Physics": ["physics"],
    "Law and Government": ["law ", "legal", "llb", "attorney", "solicitor", "litigation", "regulation"],
    "Economics and Accounting": ["accounting", "finance", "economics", "audit", "bookkeeping", "tax"],
    "Sales and Marketing": ["sales", "marketing", "advertis", "brand"],
    "Customer and Personal Service": ["customer service", "client service", "hospitality"],
    "Administration and Management": ["management", "administration", "leadership", "operations manager"],
    "Transportation": ["driving", "driver", "truck", "logistics", "fleet", "transport"],
    "Building and Construction": ["construction", "building", "carpentry", "masonry", "plumbing"],
    "Design": ["design", "drafting", "cad "],
    "Mechanical": ["machinery", "mechanic", "maintenance of equipment"],
    "Food Production": ["agricultur", "farming", "crop", "livestock"],
    "Personnel and Human Resources": ["human resources", "recruitment", "hr "],
    "Public Safety and Security": ["security", "safety", "police", "fire"],
    "Communications and Media": ["journalism", "media", "broadcast"],
    "English Language": ["english literature", "writing", "editing"],
    "Geography": ["geography", "gis"],
    "Sociology and Anthropology": ["sociolog", "anthropolog", "public health", "community health"],
}


def _pattern(terms):
    # A term must start a word (so "gis" does not match inside "gynecologist") and may continue it.
    # Terms written with a trailing space ("md ", "law ") must match the whole word only.
    parts = [re.escape(t.strip()) + (r"[a-z]*" if t.strip()[-1].isalpha() and not t.endswith(" ") else "") for t in terms]
    return re.compile(r"(?<![a-z0-9])(?:" + "|".join(sorted(parts, key=len, reverse=True)) + r")(?![a-z0-9])")


KNOWLEDGE_PATTERNS = {area: _pattern(terms + [area.lower()]) for area, terms in KNOWLEDGE_TERMS.items()}


def normalise(text):
    text = text.lower()
    for british, american in SPELLING:
        text = text.replace(british, american)
    words = re.findall(r"[a-z0-9+#]+", text)
    return " ".join(w[:-1] if len(w) > 4 and w.endswith("s") and not w.endswith("ss") else w for w in words)


@lru_cache(maxsize=1)
def titles():
    if not DATA.exists():
        return {}, {}
    raw = json.loads(DATA.read_text(encoding="utf-8"))
    return raw["titles"], raw["phrases"]


def _sections(text):
    """(section, line) for every non-empty line, with extra low-weight headings (referees, publications...)."""
    section, out = "other", []
    for raw in text.splitlines():
        line = raw.strip().strip("•●▪- ").strip()
        if not line:
            continue
        if LOW_HEADINGS.match(line):
            section = "low"
            continue
        found = next((name for name, pattern in SECTION_HEADINGS.items() if pattern.match(line)), None)
        if found:
            section = found
            continue
        out.append((section, line))
    return out


def extract_career_evidence(text):
    names, phrases = titles()
    occupations = defaultdict(lambda: {"weight": 0.0, "mentions": 0, "matched": set(), "sections": set(), "evidence": []})
    knowledge = defaultdict(lambda: {"weight": 0.0, "terms": set(), "examples": []})
    lines = _sections(text)
    for section, line in lines:
        weight = SECTION_WEIGHT[section]
        words = normalise(line).split()
        used = [False] * len(words)
        # Longest phrases first, so "obstetrician and gynecologist" wins over "gynecologist".
        for size in range(min(MAX_WORDS, len(words)), 0, -1):
            for i in range(len(words) - size + 1):
                if any(used[i:i + size]):
                    continue
                phrase = " ".join(words[i:i + size])
                codes = phrases.get(phrase)
                if not codes:
                    continue
                for j in range(i, i + size):
                    used[j] = True
                for code in codes:
                    item = occupations[code]
                    item["weight"] += weight / len(codes)
                    item["mentions"] += 1
                    item["matched"].add(phrase)
                    item["sections"].add(section)
                    if len(item["evidence"]) < MAX_EVIDENCE and line not in item["evidence"]:
                        item["evidence"].append(line[:240])
        lower = re.sub(r"\s+", " ", line.lower())
        for british, american in SPELLING:
            lower = lower.replace(british, american)
        for area, pattern in KNOWLEDGE_PATTERNS.items():
            # Whole CV words that start with a knowledge term ("laparoscop" -> "laparoscopic").
            words = {m.group(0).strip(" .,;:()") for m in pattern.finditer(lower)}
            if words:
                knowledge[area]["weight"] += weight
                knowledge[area]["terms"].update(w for w in words if w)
                if section != "low" and len(knowledge[area]["examples"]) < 2 and line[:240] not in knowledge[area]["examples"]:
                    knowledge[area]["examples"].append(line[:240])
    ranked = sorted(occupations.items(), key=lambda kv: (-kv[1]["weight"], kv[0]))[:MAX_OCCUPATIONS]
    return {
        "method": METHOD,
        "occupations": [{"code": code, "title": names.get(code, code), "weight": round(v["weight"], 3),
                         "mentions": v["mentions"], "matched": sorted(v["matched"]), "sections": sorted(v["sections"]),
                         "evidence": v["evidence"]} for code, v in ranked if v["weight"] >= MIN_WEIGHT],
        "knowledge_areas": [{"area": area, "weight": round(v["weight"], 3), "terms": sorted(v["terms"])[:12],
                             "examples": v["examples"]}
                            for area, v in sorted(knowledge.items(), key=lambda kv: -kv[1]["weight"]) if v["weight"] >= MIN_WEIGHT],
        "note": "Explicit O*NET job-title and knowledge-term matches in the CV text; used by Component 03 when the CV names no tools.",
    }
