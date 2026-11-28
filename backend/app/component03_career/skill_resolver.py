"""Map everyday CV tool names onto O*NET technology names, for every occupation.

The exported matcher only knows 43 hand-written aliases, almost all for software
development (Python, React...). O*NET names most tools with a vendor or a suffix,
so common CV names were silently dropped for non-IT careers:

    "AutoCAD"    -> "Autodesk AutoCAD"           (vendor prefix)
    "MATLAB"     -> "The MathWorks MATLAB"
    "MEDITECH"   -> "MEDITECH software"          (suffix)
    "Omnitracs"  -> "Omnitracs Performance Monitoring"

This runs BEFORE the unchanged matcher and only renames a skill to an exact catalogue
name; levels are never changed and nothing is invented. A name is resolved only when
the match is unambiguous enough (see the rules in `resolve`); otherwise it stays
unrecognised and is reported as before.
"""
from .job_matching_training_output import inference

MIN_LENGTH = 3
MAX_PREFIX_CANDIDATES = 10      # "Allscripts" -> 6 products is fine; "Microsoft" -> hundreds is ambiguous
MAX_VENDOR_WORDS = 3            # "the mathworks matlab": up to 3 words before the CV name
GENERIC = {
    "software", "data", "management", "analysis", "analytics", "design", "testing", "office", "cloud", "web",
    "mobile", "security", "database", "databases", "network", "networking", "system", "systems", "computer",
    "computers", "internet", "email", "online", "digital", "tools", "tool", "programming", "development",
    "microsoft", "google", "adobe", "oracle", "ibm", "apple", "autodesk", "the", "and", "for", "spreadsheet",
    "spreadsheets", "word processing", "medical", "accounting", "project", "reporting", "scheduling",
}

_index = None
_index_model = None


def _keys():
    """Catalogue keys with how many occupations use each (more common = safer default)."""
    global _index, _index_model
    if _index is None or _index_model is not inference.model:
        uses = {}
        for job in inference.jobs:
            for key in job["tech"]:
                uses[key] = uses.get(key, 0) + 1
        _index = {key: uses.get(key, 0) for key in inference.IDF}
        _index_model = inference.model
    return _index


def _pick(candidates, uses):
    return min(candidates, key=lambda k: (-uses[k], len(k), k)) if candidates else None


def resolve(name):
    """Catalogue key for a CV tool name the matcher does not recognise, or None."""
    if inference.tech_key(name) in inference.IDF:
        return None                                   # already recognised: leave it alone
    n = inference.norm(name)
    if len(n) < MIN_LENGTH or n in GENERIC:
        return None
    uses = _keys()
    # 1. Same name plus a generic suffix: "meditech" -> "meditech software".
    for suffix in (" software", " ehr software", " system", " systems"):
        if n + suffix in uses:
            return n + suffix
    # 2. Same product with a vendor in front: "autocad" -> "autodesk autocad".
    vendor = [k for k in uses if k.endswith(" " + n) and len(k[: -len(n) - 1].split()) <= MAX_VENDOR_WORDS]
    if vendor:
        return _pick(vendor, uses)
    # 3. Product family that starts with the name: "omnitracs" -> "omnitracs performance monitoring".
    family = [k for k in uses if k.startswith(n + " ")]
    if 0 < len(family) <= MAX_PREFIX_CANDIDATES:
        return _pick(family, uses)
    return None


def _catalogue_name(key):
    """A display name that the matcher maps back to exactly `key`."""
    for name in (inference.TECH_LABELS.get(key, key), key):
        if inference.tech_key(name) == key:
            return name
    return None


def resolve_profile(tech_input):
    """Copy of a schema 1.0 technical profile with resolvable names renamed.

    Returns (profile, renamed) where renamed maps catalogue name -> original CV name.
    If two CV names land on the same catalogue tool, the higher level is kept.
    """
    items = [dict(item) for item in tech_input["technical_skills"]]      # never mutate the caller's profile
    taken = {inference.tech_key(item["name"]): item for item in items
             if inference.tech_key(item["name"]) in inference.IDF}
    skills, renamed = [], {}
    for item in items:
        key = resolve(item["name"])
        new_name = _catalogue_name(key) if key else None
        if not new_name:
            skills.append(item)
            continue
        if key in taken:                                  # duplicate of a skill already on the profile
            taken[key]["level"] = max(taken[key]["level"], item["level"])
            continue
        resolved = {**item, "name": new_name}
        taken[key] = resolved
        skills.append(resolved)
        renamed[new_name] = item["name"]
    return {**tech_input, "technical_skills": skills}, renamed
