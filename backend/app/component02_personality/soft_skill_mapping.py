"""Big Five traits (0-1) -> the 18 O*NET soft skills (levels 1-5) that Component 03's model uses.

Component 03's career model was trained on the 18 O*NET "Skills" below. Component 2 measures the
Big Five, so each soft skill is ESTIMATED as a weighted mix of the traits most closely related to
it (weights sum to 1; Neuroticism enters inverted, as emotional stability):

    level = 1 + 4 x sum(weight x trait)          (1 = low, 5 = high)

The weights are a transparent rule table chosen from the meaning of each skill (e.g. Speaking and
Persuasion draw on Extraversion; Time Management and Monitoring on Conscientiousness; Critical
Thinking and Active Learning on Openness). They are an estimate to be validated, not measured
skill levels, and the profile says so.
"""
TRAITS = ("OPN", "CON", "EXT", "AGR", "STA")   # STA = emotional stability = 1 - NEU
MAPPING_VERSION = "big5_to_onet_soft_skills_v1"

WEIGHTS = {
    "Reading Comprehension":             {"OPN": 0.6, "CON": 0.4},
    "Active Listening":                  {"AGR": 0.6, "EXT": 0.2, "CON": 0.2},
    "Writing":                           {"OPN": 0.5, "CON": 0.5},
    "Speaking":                          {"EXT": 0.7, "STA": 0.3},
    "Critical Thinking":                 {"OPN": 0.6, "CON": 0.4},
    "Active Learning":                   {"OPN": 0.7, "CON": 0.3},
    "Learning Strategies":               {"OPN": 0.5, "CON": 0.5},
    "Monitoring":                        {"CON": 0.7, "STA": 0.3},
    "Social Perceptiveness":             {"AGR": 0.6, "EXT": 0.2, "OPN": 0.2},
    "Coordination":                      {"CON": 0.4, "AGR": 0.3, "EXT": 0.3},
    "Persuasion":                        {"EXT": 0.7, "OPN": 0.3},
    "Negotiation":                       {"EXT": 0.4, "AGR": 0.3, "STA": 0.3},
    "Instructing":                       {"EXT": 0.4, "AGR": 0.3, "CON": 0.3},
    "Service Orientation":               {"AGR": 0.7, "CON": 0.3},
    "Complex Problem Solving":           {"OPN": 0.5, "CON": 0.3, "STA": 0.2},
    "Judgment and Decision Making":      {"CON": 0.4, "STA": 0.4, "OPN": 0.2},
    "Time Management":                   {"CON": 0.8, "STA": 0.2},
    "Management of Personnel Resources": {"EXT": 0.4, "CON": 0.3, "AGR": 0.3},
}


def soft_skills(traits):
    """[{name, level, evidence}] for the 18 soft skills from Big Five traits {OPN..NEU: 0-1}."""
    missing = [t for t in ("OPN", "CON", "EXT", "AGR", "NEU") if traits.get(t) is None]
    if missing:
        raise ValueError(f"Big Five traits missing: {', '.join(missing)}")
    values = {**{t: float(traits[t]) for t in ("OPN", "CON", "EXT", "AGR")}, "STA": 1.0 - float(traits["NEU"])}
    out = []
    for name, weights in WEIGHTS.items():
        score = sum(w * values[t] for t, w in weights.items())
        drivers = ", ".join(f"{t}" for t, _ in sorted(weights.items(), key=lambda kv: -kv[1]))
        out.append({"name": name, "level": round(1 + 4 * min(max(score, 0.0), 1.0), 2),
                    "evidence": f"Estimated from Big Five traits ({drivers})"})
    return out
