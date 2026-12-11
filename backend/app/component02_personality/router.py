import json
from pathlib import Path

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from datetime import datetime, timezone

from . import explain, fusion, norms, profile_store, psychometric, sjt, soft_skill_mapping, study_store
from .schemas import (AssessRequest, AssessResponse, QuestionnaireResponse, QuestionnaireScoreRequest,
                      QuestionnaireScoreResponse, SjtResponse, SjtScoreRequest, SjtScoreResponse,
                      TextTraitRequest, TextTraitResponse)

TRAIT_NAMES = {"OPN": "Openness", "CON": "Conscientiousness", "EXT": "Extraversion",
               "AGR": "Agreeableness", "NEU": "Neuroticism"}

router = APIRouter(prefix="/api/personality", tags=["Personality Profile"])
_bearer = HTTPBearer(auto_error=False)


WRITING_CONFIG = Path(__file__).parent / "config" / "writing.json"


def check_writing(answers: list[str]) -> list[str]:
    """FR-02: every open-ended answer needs a minimum length, and a maximum protects the server (config/writing.json).
    Returns the non-empty answers."""
    rules = json.loads(WRITING_CONFIG.read_text(encoding="utf-8"))
    given = [a for a in answers if a and a.strip()]
    if len(given) < rules["min_answers"]:
        raise HTTPException(422, f"Please answer all {rules['min_answers']} questions.")
    if len(given) > rules["max_answers"]:
        raise HTTPException(422, f"Please send only the {rules['max_answers']} answers.")
    long = [i + 1 for i, a in enumerate(given)
            if len(a.split()) > rules["max_words_per_answer"] or len(a) > rules["max_characters_per_answer"]]
    if long:
        raise HTTPException(422, f"Each answer can have at most {rules['max_words_per_answer']} words "
                                 f"(too long: answer {', '.join(map(str, long))}).")
    short = [i + 1 for i, a in enumerate(given) if len(a.split()) < rules["min_words_per_answer"]]
    if short:
        raise HTTPException(422, f"Each answer needs at least {rules['min_words_per_answer']} words "
                                 f"(too short: answer {', '.join(map(str, short))}).")
    return given


def _current_cv(candidate_id):
    """Assessment ID of the candidate's latest CV (Component 1), or None."""
    from ..component01_skill import repository as skill_repository
    latest = skill_repository.latest_assessment(candidate_id)
    return latest.get("assessment_id") if latest else None


def _candidate(credentials):
    """Component 1 candidate ID for a CV session token, or None (the assessment still works without one)."""
    if not credentials:
        return None
    from ..component01_skill import repository as skill_repository
    return skill_repository.candidate_for_token(credentials.credentials)


@router.get("/test")
def test_component():
    return {"component": "Personality Profile", "status": "working"}


@router.get("/profile", summary="Get the sample skill profile")
def get_profile():
    return json.loads(Path(__file__).with_name("soft_skills.json").read_text(encoding="utf-8"))


@router.post("/text-traits", response_model=TextTraitResponse,
             summary="Big Five estimate from free-text answers (behavioural text model)")
def text_traits(body: TextTraitRequest):
    # Imported here so the app still starts if the model's packages are missing.
    from .text_trait import get_predictor

    answers = check_writing(body.answers)
    try:
        traits = get_predictor().predict(answers)
    except ValueError as exc:  # fewer than 20 words
        raise HTTPException(422, str(exc)) from exc
    words = sum(len(a.split()) for a in answers)
    return TextTraitResponse(word_count=words, traits=traits, percentiles=norms.text_percentiles(traits),
                             trait_names=TRAIT_NAMES)


@router.get("/questionnaire", response_model=QuestionnaireResponse,
            summary="Big Five questionnaire items (IPIP-50) in display order")
def questionnaire():
    instrument = psychometric.load_instrument()
    return QuestionnaireResponse(name=instrument["name"], version=instrument["version"],
                                 scale_labels=instrument["scale"]["labels"],
                                 items=psychometric.presented_items(instrument))


@router.post("/questionnaire/score", response_model=QuestionnaireScoreResponse,
             summary="Score questionnaire answers into normalised Big Five traits (T_psy)")
def score_questionnaire(body: QuestionnaireScoreRequest):
    try:
        result = psychometric.score_responses(body.responses, psychometric.load_instrument())
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return QuestionnaireScoreResponse(**result, trait_names=TRAIT_NAMES)


@router.get("/sjt", response_model=SjtResponse,
            summary="Situational judgement scenarios in display order (scoring key not included)")
def sjt_scenarios():
    key = sjt.load_key()
    return SjtResponse(name=key["name"], version=key["version"], status=key["status"],
                       instruction=key["instruction"], scenarios=sjt.presented_scenarios(key))


@router.post("/sjt/score", response_model=SjtScoreResponse,
             summary="Encode situational judgement choices into Big Five trait tendencies")
def score_sjt(body: SjtScoreRequest):
    key = sjt.load_key()
    try:
        result = sjt.score_responses(body.responses, key)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return SjtScoreResponse(**result, key_version=key["version"], key_status=key["status"], trait_names=TRAIT_NAMES)


@router.post("/assess", response_model=AssessResponse,
             summary="Score all sources and return the fused profile with the Personality Consistency Score")
def assess(body: AssessRequest, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)] = None):
    sources, text_explanation, answers = {}, None, None
    _check_context(body.study)
    try:
        if body.questionnaire:
            sources["questionnaire"] = psychometric.score_responses(body.questionnaire, psychometric.load_instrument())
        if body.sjt:
            sources["situational_judgement"] = sjt.score_responses(body.sjt, sjt.load_key())
        if body.answers and any(a.strip() for a in body.answers):
            from .text_trait import get_predictor
            answers = check_writing(body.answers)
            p_high, text_explanation = get_predictor().predict_explained(answers)
            sources["text"] = {"traits": p_high, "percentiles": norms.text_percentiles(p_high),
                               "word_count": sum(len(a.split()) for a in answers)}
        result = fusion.combine(sources.get("questionnaire"), sources.get("situational_judgement"), sources.get("text"))
        result["explanations"] = explain.build(result, body.questionnaire, body.sjt, text_explanation)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    response = AssessResponse(**result, sources=sources, trait_names=TRAIT_NAMES,
                              generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    # Signed-in students (Component 1 CV session token): save the result for Component 03.
    candidate = _candidate(credentials)
    if candidate and all(response.traits.get(t) is not None for t in ("OPN", "CON", "EXT", "AGR", "NEU")):
        profile_store.save(candidate, {"assessment_id": _current_cv(candidate),
                                       "traits": response.traits, "confidence": response.confidence,
                                       "consistency": response.consistency, "behavioural": response.behavioural,
                                       "fusion_version": response.fusion_version, "scale": response.scale,
                                       "evidence": {t: e["top_evidence"] for t, e in response.explanations.items()},
                                       "sources": sorted(sources), "generated_at": response.generated_at,
                                       "soft_skills": soft_skill_mapping.soft_skills(response.traits),
                                       "mapping_version": soft_skill_mapping.MAPPING_VERSION})
        response.saved_for_candidate = candidate
    if body.study and body.study.consent:
        response.study_status, response.study_id = _save_study(body, answers, response)
    return response


# ------------------------------------------------------------------ research participation (proposal 3.2)
@router.get("/study", summary="Research participation information, consent text and background questions")
def study_information():
    cfg = study_store.load_config()
    return {"open": study_store.is_open(), **{k: cfg[k] for k in (
        "version", "title", "summary", "points", "contact", "agree_label", "context_questions")}}


@router.delete("/study/{study_id}", summary="Withdraw from the study: deletes everything saved under this study ID")
def withdraw_from_study(study_id: str):
    if not study_store.withdraw(study_id):
        raise HTTPException(404, "No saved answers under this study ID.")
    return {"study_id": study_id, "withdrawn": True}


def _check_context(study):
    """Background answers must be one of the listed options (no free text, so nothing identifying)."""
    if not (study and study.consent):
        return
    questions = {q["id"]: q["options"] for q in study_store.load_config()["context_questions"]}
    bad = [k for k, v in study.context.items() if k not in questions or v not in questions[k]]
    if bad:
        raise HTTPException(422, f"Unknown background answer: {', '.join(bad)}")


def _save_study(body, answers, response):
    cfg = study_store.load_config()
    if not study_store.is_open():
        return "not_collecting", None
    if body.study.consent_version != cfg["version"]:
        return "consent_outdated", None              # the information changed: the student must agree again
    record = {
        "context": body.study.context,
        "versions": {"instrument": psychometric.load_instrument()["version"], "sjt_key": sjt.load_key()["version"],
                     "fusion": response.fusion_version, "norms": norms.load_norms()["built"]},
        "questionnaire": body.questionnaire, "sjt": body.sjt, "answers": answers,
        "result": {"traits": response.traits, "behavioural": response.behavioural, "confidence": response.confidence,
                   "consistency": response.consistency, "sources": response.sources,
                   "evidence": {t: e["top_evidence"] for t, e in response.explanations.items()}},
    }
    return "saved", study_store.save(body.study.study_id, cfg["version"], record)


@router.get("/profile/{candidate_id}", summary="The candidate's own soft-skill profile (from their saved assessment)",
            description=("Schema 1.0 soft-skill profile for Component 03, estimated from the candidate's saved Big Five "
                         "result, with the Personality Consistency Score so Component 03 can decide how much to trust it. "
                         "Requires the candidate's Component 1 access token. 404 until an assessment is saved. "
                         "See component02_personality/INTEGRATION.md."))
def candidate_profile(candidate_id: str, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)] = None):
    owner = _candidate(credentials)
    if not owner:
        raise HTTPException(401, "A valid candidate access token is required.")
    if owner != candidate_id:
        raise HTTPException(403, "You cannot access another candidate profile.")
    saved = profile_store.load(candidate_id)
    if not saved:
        raise HTTPException(404, "No personality assessment saved for this candidate yet.")
    # A personality result belongs to the CV it was completed with; a newer CV needs a new one.
    if saved.get("assessment_id") != _current_cv(candidate_id):
        raise HTTPException(404, "The saved personality assessment belongs to a previous CV.")
    return {"schema_version": "1.0", "candidate_id": candidate_id, "soft_skills": saved["soft_skills"],
            "source": "component02_assessment", "traits": saved["traits"], "assessment_sources": saved["sources"],
            "generated_at": saved["generated_at"], "mapping_version": saved["mapping_version"],
            "score_meaning": "Soft-skill levels 1-5 ESTIMATED from the Big Five result (see soft_skill_mapping.py).",
            # None when only the questionnaire was done, or for results saved before consistency was stored.
            "consistency": _consistency_summary(saved.get("consistency")),
            "fusion_version": saved.get("fusion_version"), "scale": saved.get("scale"),
            # Ranked answers behind each trait (proposal 4.1); None for results saved before explanations.
            "evidence": saved.get("evidence")}


def _consistency_summary(consistency):
    """The Personality Consistency Score in the shape Component 03 reads (see INTEGRATION.md)."""
    if not consistency:
        return None
    return {"score": consistency["score"], "band": consistency["band"]["label"],
            "meaning": consistency["band"]["meaning"], "flagged_traits": consistency["flagged_traits"],
            "flag_threshold": consistency["threshold"],
            "per_trait": {t: {k: p[k] for k in ("questionnaire", "behavioural", "divergence", "flagged", "direction")}
                          for t, p in consistency["per_trait"].items()}}
