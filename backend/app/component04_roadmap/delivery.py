# Owner: Dewmi - Component 04. Drafted with an AI assistant, checked by the tests, and reviewed by the C4 author.
"""System-decided lesson delivery: a rule-based, explainable delivery policy (not a learned model).

The student adapts to the roadmap; the SYSTEM decides how each lesson is delivered. For every lesson the system scores
five delivery formats and orders them. Every format that exists for the topic stays in the lesson: only the order
changes, and the first one (the lead) is where the lesson starts after the core explanation ("How it works").

    score(format) = topic fit (0-3) + result signal (0-2) + level signal (0-1) + preference (0 or 1)

  topic fit      TOPIC_FIT[topic delivery_type][format]: an author-assigned teaching decision per topic type
  result signal  from the stored adaptive decision: focused (quiz 50-80 %) -> +2 interactive.
                 Re-teach (foundation after a low score, a prerequisite revisit or a failed check) -> the lead is the
                 best-scoring format that was NOT the lead when the topic was last failed (avoid_lead).
  level signal   Novice learner profile or Beginner entry stage -> +1 worked_example; Experienced -> +1 hands_on
  preference     +1 to each format the student said they prefer (never more than +1 per format)

Ties follow TIE_ORDER. Preference guard: the preference may change the lead only to a format whose topic fit is at most
1 below the lead the system would choose without the preference. So the preference can break a tie, but it can never
beat the topic or the quiz results. Pure functions only (no database, web framework or AI calls), so every decision
can be tested and explained.
"""
FORMATS = ("video", "worked_example", "interactive", "reading", "hands_on")
TIE_ORDER = ("worked_example", "video", "interactive", "reading", "hands_on")   # example, see it, try it, read, build
DELIVERY_TYPES = ("syntax", "procedure", "layout", "concept")

# Author-assigned teaching decisions (reviewed by the C4 author; lecturer review planned), not learned values.
TOPIC_FIT = {
    "syntax":    dict(video=1, worked_example=2, interactive=3, reading=1, hands_on=1),   # learned by trying code
    "procedure": dict(video=1, worked_example=3, interactive=1, reading=1, hands_on=2),   # a walkthrough, then doing it
    "layout":    dict(video=3, worked_example=2, interactive=1, reading=1, hands_on=2),   # the result must be seen
    "concept":   dict(video=3, worked_example=2, interactive=1, reading=2, hands_on=0),   # explained, then read more
}
FOCUSED_BONUS = 2
LEVEL_BONUS = 1
# Fallback for AI-generated topics, which have no author-assigned delivery_type: the worked example's language.
LANGUAGE_FALLBACK = {"python": "syntax", "javascript": "syntax", "java": "syntax", "sql": "syntax", "bash": "procedure",
                     "html": "layout", "css": "layout"}
# Form learning methods that name a lesson format. The others (online courses, instructor-led, group, other) only
# affect the extra resources (analysis.recommend_resources), never the order of a lesson.
METHOD_FORMAT = {"video_tutorials": "video", "reading": "reading", "interactive_exercises": "interactive",
                 "hands_on_projects": "hands_on"}
METHOD_LABELS = {"online_courses": "online courses", "video_tutorials": "video tutorials",
                 "reading": "reading documentation and books", "hands_on_projects": "hands-on projects",
                 "interactive_exercises": "interactive coding exercises", "instructor_led": "instructor-led classes",
                 "group_learning": "group learning", "other": "another learning method"}
FORMAT_NAMES = {"video": "the video", "worked_example": "the worked example", "interactive": "the interactive exercises",
                "reading": "the extra reading", "hands_on": "the practical task"}
TYPE_PHRASES = {"syntax": "writing code (syntax)", "procedure": "following a step-by-step process (procedure)",
                "layout": "how a page looks (layout)", "concept": "an idea you need to understand (concept)"}


def delivery_type(topic):
    """The topic's author-assigned delivery_type; for AI-generated topics, a fallback from the example's language."""
    if topic.get("delivery_type") in DELIVERY_TYPES:
        return topic["delivery_type"]
    return LANGUAGE_FALLBACK.get(((topic.get("example") or {}).get("language") or "").lower(), "concept")


def pending_decision(progress):
    """'reteach', 'focused' or None, from the stored decision of a topic that needs revision."""
    if (progress or {}).get("state") != "needs_revision":
        return None
    return {"foundation": "reteach", "focused": "focused"}.get(progress.get("next_mode"))


def available_formats(topic, extras=None):
    """The formats that exist for this lesson (the same rules tutor.compose_lesson uses to build them)."""
    extras = extras or {}
    out = []
    if (topic.get("video") and not topic.get("ai_generated")) or extras.get("video"):
        out.append("video")
    out.append("worked_example")
    if topic.get("exercises"):
        out.append("interactive")
    if extras.get("reading"):
        out.append("reading")
    out.append("hands_on")
    return out


def extra_content_rule(dtype, decision, has_curated_video):
    """Which dataset resources the system adds inside the lesson, and where to look (the checkbox never decides this).
    Returns {"reading": direction or None, "video": direction or None}; direction "down" = at the topic's stage, else the
    nearest stage BELOW (never above); "up" = at the stage, else the nearest stage ABOVE.
      reading  a re-teach gets a second explanation in other words, at or below the topic's stage; a concept topic gets
               a document at its stage (or, only if none exists there, the closest one above)
      video    only when the topic has no curated video: a re-teach (at or below), or a layout or concept topic (at or above)"""
    reading = "down" if decision == "reteach" else "up" if dtype == "concept" else None
    video = None
    if not has_curated_video:
        video = "down" if decision == "reteach" else "up" if dtype in ("layout", "concept") else None
    return dict(reading=reading, video=video)


def _join(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _names(formats):
    return _join(FORMAT_NAMES[f] for f in formats)


def _labels(methods):
    return _join(METHOD_LABELS[m] for m in methods)


def _ranked(candidates, scores):
    return sorted(candidates, key=lambda f: (-scores[f], TIE_ORDER.index(f)))


def choose_delivery(topic, progress, profile, preferences, available=None, cfg=None):
    """The delivery the system chooses for one lesson.

    topic        a curated or AI topic (delivery_type, or the example language as a fallback)
    progress     the topic's saved progress row ({} if none): state, next_mode (the stored decision), avoid_lead,
                 source, last_score
    profile      dict(level=learner profile level, entry_stage=the student's entry stage for this skill)
    preferences  the learning methods from the form (one input, worth at most +1 per format)
    available    the formats that exist for this lesson (default: all five)
    Returns dict(delivery_type, lead, order, lead_text, reasons, scores, decision, avoided, guard_applied,
    lead_without_preference)."""
    cfg = cfg or {}
    partial = cfg.get("partial_threshold", 0.5)
    progress, profile, preferences = progress or {}, profile or {}, list(preferences or [])
    dtype = delivery_type(topic)
    fit = TOPIC_FIT[dtype]
    avail = [f for f in FORMATS if f in (FORMATS if available is None else available)]
    decision = pending_decision(progress)
    result = {f: 0 for f in FORMATS}
    if decision == "focused":
        result["interactive"] = FOCUSED_BONUS
    level_name, entry = profile.get("level"), profile.get("entry_stage")
    novice, beginner, experienced = level_name == "Novice", entry == "Beginner", level_name == "Experienced"
    level = {f: 0 for f in FORMATS}
    if novice or beginner:
        level["worked_example"] = LEVEL_BONUS
    if experienced:
        level["hands_on"] = LEVEL_BONUS
    preferred = {METHOD_FORMAT[m] for m in preferences if m in METHOD_FORMAT}
    pref = {f: int(f in preferred) for f in FORMATS}
    system = {f: fit[f] + result[f] + level[f] for f in FORMATS}
    total = {f: system[f] + pref[f] for f in FORMATS}

    avoid = progress.get("avoid_lead") if decision == "reteach" else None
    candidates = [f for f in avail if f != avoid] or avail
    lead_system, lead_pref = _ranked(candidates, system)[0], _ranked(candidates, total)[0]
    guard = lead_pref != lead_system and fit[lead_pref] < fit[lead_system] - 1
    lead = lead_system if guard else lead_pref
    order = [lead] + _ranked([f for f in avail if f != lead], total)

    # Reason text, in the order the factors matter: topic, results, level, preference.
    best = [f for f in FORMATS if fit[f] == max(fit.values())]
    plural = len(best) > 1 or best == ["interactive"]                # "the interactive exercises fit"
    line = f"Topic: this topic is about {TYPE_PHRASES[dtype]}, so {_names(best)} {'fit' if plural else 'fits'} it best."
    missing = [f for f in best if f not in avail]
    if missing:
        line += f" ({_names(missing)[0].upper() + _names(missing)[1:]} is not available for this topic.)"
    reasons = [line]
    if decision == "reteach":
        source, last = progress.get("source"), progress.get("last_score")
        why = ("you came back to this topic because a later topic builds on it" if source == "prerequisite" else
               "the quick check showed gaps in this topic" if source == "diagnostic" else
               f"your last quiz score was below {partial:.0%}" if last is not None and last < partial else
               "you missed the same ideas in more than one quiz")
        if avoid in avail and avoid != lead:
            reasons.append(f"Results: {why}, so this time the lesson starts with {FORMAT_NAMES[lead]} instead of {FORMAT_NAMES[avoid]}.")
        else:
            reasons.append(f"Results: {why}, so the lesson is taught again in the step-by-step version.")
    elif decision == "focused":
        reasons.append("Results: your last quiz showed some gaps, so the interactive exercises get extra weight to practise them.")
    parts = []
    if novice or beginner:
        who = " and ".join(x for x in ("you start this skill at Beginner" if beginner else "",
                                       "your learner profile is Novice" if novice else "") if x)
        parts.append(f"{who}, so the worked example gets extra weight")
    if experienced:
        parts.append("your learner profile is Experienced, so the practical task gets extra weight")
    if parts:
        reasons.append("Level: " + "; ".join(parts) + ".")
    format_methods = list(dict.fromkeys(m for m in preferences if m in METHOD_FORMAT))
    other_methods = list(dict.fromkeys(m for m in preferences if m not in METHOD_FORMAT and m in METHOD_LABELS))
    mentioned = []
    if lead != lead_system:
        mentioned = [m for m in format_methods if METHOD_FORMAT[m] == lead]
        reasons.append(f"Preference: your preference for {_labels(mentioned)} tipped the balance: without it, the lesson "
                       f"would start with {FORMAT_NAMES[lead_system]}.")
    elif guard:
        mentioned = [m for m in format_methods if METHOD_FORMAT[m] == lead_pref]
        reasons.append(f"Preference: your preference for {_labels(mentioned)} was considered, but this topic fits "
                       f"{FORMAT_NAMES[lead]} much better, so the lesson still starts with it.")
    rest = [m for m in format_methods if m not in mentioned and METHOD_FORMAT[m] in avail]
    absent = [m for m in format_methods if METHOD_FORMAT[m] not in avail]
    if rest:
        reasons.append(f"Preference: your preference for {_labels(rest)} was also considered.")
    for m in absent:
        reasons.append(f"Preference: your preference for {METHOD_LABELS[m]} was considered, but this lesson has no "
                       f"{FORMAT_NAMES[METHOD_FORMAT[m]][4:]}.")
    if other_methods:
        reasons.append(f"Preference: your preference for {_labels(other_methods)} is used to choose the extra resources, "
                       "not the order of this lesson.")
    return dict(delivery_type=dtype, lead=lead, order=order, lead_text=f"Starts with: {FORMAT_NAMES[lead]}.",
                reasons=reasons, decision=decision, avoided=avoid, guard_applied=guard, lead_without_preference=lead_system,
                scores={f: dict(topic=fit[f], results=result[f], level=level[f], preference=pref[f], total=total[f])
                        for f in avail})
