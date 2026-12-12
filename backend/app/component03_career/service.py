"""Fetch component profiles over HTTP and run the unchanged exported matcher.

Flow for every career API request:
  Component 1 (CV technical skills) + Component 2 (soft skills)
      -> validate & adapt -> XGBoost matcher (inference.py) -> ranked jobs + SHAP.
"""
import asyncio
import logging
import math
import os
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Lock
from urllib.parse import quote, urlsplit

import httpx
from dotenv import load_dotenv
from fastapi import HTTPException, Request
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from . import contrast, effort, experience, manual_skills, personality_xai, explanation_quality, goal, insights, narrative, onet_fit, sandbox, skill_resolver, transition
from .job_matching_training_output import inference
from .schemas import SoftProfile
from .profile_adapter import adapt_technical_profile, assessment_confidence

logger = logging.getLogger(__name__)
_inference_lock = Lock()


def _load_matcher():
    model = inference.load_saved_matcher(Path(inference.__file__).parent)
    model.set_params(device="cpu", n_jobs=1)


# Runs once when the server starts: load the model (so requests are fast) and
# create one shared HTTP client for calling the Component 1 and 2 APIs.
# If the model files are missing, startup fails instead of serving fake results.
@asynccontextmanager
async def career_lifespan(app):
    load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=False)
    default_base_url = f"http://127.0.0.1:{os.getenv('PORT', '8000')}"
    base_url = os.getenv("CAREER_UPSTREAM_BASE_URL", default_base_url).rstrip("/")
    timeout = float(os.getenv("CAREER_UPSTREAM_TIMEOUT_SECONDS", "10"))
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("CAREER_UPSTREAM_TIMEOUT_SECONDS must be positive")
    await run_in_threadpool(_load_matcher)
    async with httpx.AsyncClient(base_url=base_url, timeout=httpx.Timeout(timeout), trust_env=False) as client:
        app.state.career_client = client
        yield


# Call another component's API. Errors become clear HTTP codes:
# 504 = upstream timed out, 502 = upstream unreachable / bad response.
async def _fetch(client, path, headers=None):
    try:
        response = await client.get(path, headers=headers)
        response.raise_for_status()
        data = response.json()
    except httpx.TimeoutException as exc:
        raise HTTPException(504, f"Upstream profile API timed out: {path}") from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(502, f"Upstream profile API {path} returned HTTP {exc.response.status_code}") from exc
    except httpx.RequestError as exc:
        raise HTTPException(502, f"Cannot reach upstream profile API: {path}") from exc
    except ValueError as exc:
        raise HTTPException(502, f"Upstream profile API returned invalid JSON: {path}") from exc
    return data


def _predict(soft_input, technical_input):
    # Serialize access to the shared exported model/explainer; keep CPU work off the event loop.
    with _inference_lock:
        result, _ = inference.recommend_jobs(soft_input, technical_input, n_alternatives=4)
    if len(result["alternative_jobs"]) != 4:
        raise RuntimeError("The exported matcher must return five ranked jobs")
    return result


def _predict_with_insights(soft_input, technical_input, confidence_by_name):
    # Same recommendation as the three core APIs, plus the research insights
    # (counterfactuals, uncertainty, explanation stability) computed by re-running
    # the same saved model. Held under the lock because the SHAP explainer is shared.
    result = _predict(soft_input, technical_input)
    with _inference_lock:
        extra = insights.compute_insights(soft_input, technical_input, confidence_by_name, result)
    return {**result, **extra}


def _predict_with_contrast(soft_input, technical_input, target_code):
    # Same recommendation as the core APIs, plus the "Why not X?" comparison with one chosen job.
    result = _predict(soft_input, technical_input)
    if result["best_job"]["onet_soc_code"] == target_code:
        raise HTTPException(409, f"{result['best_job']['job_title']} is already your best match")
    with _inference_lock:
        extra = contrast.compute_contrast(soft_input, technical_input, result, target_code)
    return {**result, "contrast": extra}


async def _fetch_optional(client, path, headers=None):
    """Like _fetch, but None when the profile does not exist yet or is not available (404/401/403)."""
    try:
        response = await client.get(path, headers=headers)
    except Exception:                      # optional source: any failure means "use the sample profile"
        return None
    if response.status_code in (401, 403, 404):
        return None
    try:
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPStatusError, ValueError):
        return None


# Main entry point used by all three career APIs:
# 1. Pick the profile URLs (real candidate if candidate_id is given, else sample data).
# 2. Fetch Component 1 and Component 2 profiles IN PARALLEL, forwarding the user's login token.
# 3. Validate them and make sure both belong to the same candidate.
# 4. Run the model in a background thread so the server stays responsive.
async def recommend(request: Request, candidate_id: str | None = None):
    return await _run(request, candidate_id, lambda soft, tech, _conf: _predict(soft, tech), experience_fn=lambda r: r)


# The insights API: identical inputs and recommendation, plus what-if, uncertainty and stability.
async def recommend_with_insights(request: Request, candidate_id: str | None = None):
    return await _run(request, candidate_id, _predict_with_insights)


def _predict_with(extra_fn):
    # Same recommendation as the core APIs, plus one extra analysis on the same inputs (under the model lock).
    def run(soft_input, technical_input, _confidence):
        result = _predict(soft_input, technical_input)
        with _inference_lock:
            return {**result, "extra": extra_fn(soft_input, technical_input, result)}
    return run


# Dream-career goal mode: the plan that would make any chosen occupation the best match.
async def recommend_with_goal(request: Request, candidate_id: str | None, target_code: str):
    if contrast.job_index(target_code) is None:
        raise HTTPException(404, f"Unknown occupation code: {target_code}")
    return await _run(request, candidate_id, _predict_with(lambda s, t, r: goal.compute_goal(s, t, r, target_code)),
                      lambda r: {**r, "extra": experience.goal(r, target_code)})


async def _known(target_code):
    if contrast.job_index(target_code) is None:
        raise HTTPException(404, f"Unknown occupation code: {target_code}")


async def recommend_with_transition(request: Request, candidate_id: str | None, target_code: str):
    await _known(target_code)
    return await _run(request, candidate_id, _predict_with(lambda s, t, r: transition.compute_transition(s, t, r, target_code)),
                      lambda r: {**r, "extra": transition.compute_transition(None, None, r, target_code)})


async def recommend_with_effort(request: Request, candidate_id: str | None, target_code: str | None):
    if target_code:
        await _known(target_code)
    return await _run(request, candidate_id, _predict_with(lambda s, t, r: effort.compute_effort(s, t, r, target_code)))


async def recommend_with_sandbox(request: Request, candidate_id: str | None, changes: list):
    return await _run(request, candidate_id, _predict_with(lambda s, t, r: sandbox.compute_sandbox(s, t, changes)))


async def recommend_with_narrative(request: Request, candidate_id: str | None = None):
    return await _run(request, candidate_id, _predict_with(lambda s, t, r: narrative.compute_narrative(r)))


def _saved_traits(soft_input):
    """Big Five traits from the student's own saved Personality analysis, if that is what was loaded."""
    if isinstance(soft_input, dict) and soft_input.get("source") == "component02_assessment":
        return soft_input.get("traits")
    return None


async def recommend_with_interests(request: Request, candidate_id: str | None, traits: dict | None):
    def run(s, t, r):
        chosen = traits or _saved_traits(s)
        if not chosen:
            return {"error": "PERSONALITY_REQUIRED: Complete Personality analysis, or set your traits, to see your interest fit."}
        return onet_fit.interest_fit(s, t, r, chosen)
    if traits is None:
        return await _run(request, candidate_id, _predict_with(run),
                          lambda r: {**r, "extra": {"error": "PERSONALITY_REQUIRED: Set your traits to see your interest fit."}})
    return await _run(request, candidate_id, _predict_with(run),
                      lambda r: {**r, "extra": onet_fit.interest_fit(None, None, r, traits)})


async def recommend_with_knowledge(request: Request, candidate_id: str | None, areas: list):
    return await _run(request, candidate_id, _predict_with(lambda s, t, r: onet_fit.knowledge_fit(s, t, r, areas)),
                      lambda r: {**r, "extra": onet_fit.knowledge_fit(None, None, r, areas)})


# Personality XAI: SHAP + LIME over the student's Big Five traits (needs their own Component 2 result).
async def recommend_with_personality_xai(request: Request, candidate_id: str | None, override: dict | None):
    return await _run(request, candidate_id, _predict_with(lambda s, t, r: personality_xai.compute(s, t, r, override)))


# Explanation-quality metrics (exactness, sparsity, deletion faithfulness, ablation agreement).
async def recommend_with_quality(request: Request, candidate_id: str | None = None):
    return await _run(request, candidate_id, _predict_with(explanation_quality.compute_quality))


# "Why not X?": the best match compared with any occupation (by O*NET-SOC code).
async def recommend_with_contrast(request: Request, candidate_id: str | None, target_code: str):
    if contrast.job_index(target_code) is None:
        raise HTTPException(404, f"Unknown occupation code: {target_code}")
    def exp(result):
        if result["best_job"]["onet_soc_code"] == target_code:
            raise HTTPException(409, f"{result['best_job']['job_title']} is already your best match")
        return {**result, "contrast": experience.contrast(result, target_code)}
    return await _run(request, candidate_id, lambda soft, tech, _conf: _predict_with_contrast(soft, tech, target_code), exp)


async def _run(request: Request, candidate_id, predictor, experience_fn=None):
    technical_path = os.getenv('CAREER_TECHNICAL_PROFILE_PATH',
        '/api/component01/skills/{candidate_id}/details' if candidate_id else '/api/skill/profile')
    soft_path = os.getenv('CAREER_SOFT_PROFILE_PATH', '/api/personality/profile')
    if '{candidate_id}' in technical_path or '{candidate_id}' in soft_path:
        if not candidate_id or not candidate_id.strip():
            raise HTTPException(422, 'candidate_id is required for candidate profile endpoints')
    encoded_id = quote(candidate_id, safe='') if candidate_id else ''
    technical_path = technical_path.replace('{candidate_id}', encoded_id)
    soft_path = soft_path.replace('{candidate_id}', encoded_id)
    # Credentials belong to this request, never the shared client's defaults.
    headers = {'Authorization': request.headers['authorization']} if 'authorization' in request.headers else {}
    technical_input, soft_input = await asyncio.gather(
        _fetch(request.app.state.career_client, technical_path, headers),
        _fetch(request.app.state.career_client, soft_path, headers),
    )
    # The student's own Component 2 result, when they have saved one (else the sample profile above).
    soft_source = "sample"
    # The student chose "Skip" after the CV upload: CV only, never their saved personality result.
    skipped = request.headers.get('x-career-personality', '').lower() == 'skip'
    if skipped:
        soft_source = "skipped"
    if candidate_id and headers and not skipped and 'CAREER_SOFT_PROFILE_PATH' not in os.environ:   # needs the student's token
        own = await _fetch_optional(request.app.state.career_client,
                                    f"/api/personality/profile/{encoded_id}", headers)
        if own is not None:
            soft_input, soft_source = own, "component02"
    manual = manual_skills.from_request(request)
    try:
        is_assessment = isinstance(technical_input, dict) and 'skills' in technical_input
        if manual_skills.empty_assessment(technical_input):
            # Component 1 found no tools in the CV (e.g. a doctor's CV). Use tools the student added on
            # this page; otherwise match from the job titles and knowledge areas Component 1 found.
            evidence = technical_input.get('career_evidence')
            if not manual and isinstance(technical_input.get('candidate_id'), str) and experience.has_evidence(evidence):
                if candidate_id is not None and technical_input['candidate_id'] != candidate_id:
                    raise ValueError('Upstream profile candidate ID does not match the requested candidate')
                if experience_fn is None:
                    raise HTTPException(422, experience.UNAVAILABLE)
                result = await run_in_threadpool(experience.recommend, technical_input['candidate_id'], evidence)
                return await run_in_threadpool(experience_fn, result)
            if not manual or not isinstance(technical_input.get('candidate_id'), str):
                raise HTTPException(422, manual_skills.NO_SKILLS)
            confidence_by_name = {}
            technical_input = manual_skills.as_profile(technical_input['candidate_id'], manual)
        else:
            confidence_by_name = assessment_confidence(technical_input)
            technical_input = adapt_technical_profile(technical_input)
        technical_input = manual_skills.merge(technical_input, manual)
        # Added tools are self-reported: the uncertainty analysis treats them as low evidence confidence.
        confidence_by_name = {**confidence_by_name, **{item['name']: 'low' for item in manual}}
        soft = SoftProfile.model_validate(soft_input)
        if candidate_id is not None and technical_input['candidate_id'] != candidate_id:
            raise ValueError('Upstream profile candidate ID does not match the requested candidate')
        if technical_input['candidate_id'] != soft.candidate_id:
            if ((candidate_id is not None or is_assessment)
                    and urlsplit(soft_path).path.rstrip('/') == '/api/personality/profile'):
                # Component 2 currently supplies a fixed sample, as requested.
                # Bind a copy to the live candidate for the matcher's identity
                # contract; preserve every soft-skill value and the API payload.
                soft_input = {**soft_input, 'candidate_id': technical_input['candidate_id']}
            else:
                raise ValueError("Upstream profiles must have matching candidate IDs")
        # Rename everyday tool names ("AutoCAD") to O*NET names ("Autodesk AutoCAD") so careers
        # outside software development can match; levels are unchanged.
        technical_input, renamed = skill_resolver.resolve_profile(technical_input)
        manual_skills.require_recognised(technical_input)
        confidence_by_name = {**confidence_by_name, **{new: confidence_by_name[old] for new, old in renamed.items()
                                                      if old in confidence_by_name}}
        output = await run_in_threadpool(predictor, soft_input, technical_input, confidence_by_name)
        if isinstance(output, dict):
            output["soft_source"] = soft_source
        return output
    except HTTPException:
        raise
    except ValidationError as exc:
        raise HTTPException(502, "Invalid upstream profile: expected a completed cv_evidence_rubric_v1 assessment (levels 1 to 5) or schema_version 1.0 profiles (levels 0 to 5), with nonempty candidate IDs and skill names") from exc
    except ValueError as exc:
        raise HTTPException(502, f"Invalid upstream profile: {exc}") from exc
    except Exception as exc:
        logger.exception("Career inference failed")
        raise HTTPException(500, "Career inference failed; check backend logs") from exc


def metadata(result):
    return {key: value for key, value in result.items() if key not in {"best_job", "alternative_jobs"}}
