"""Component 3 REST APIs (see all of them at /docs).

All three endpoints run the SAME recommendation (service.recommend) and return a
different part of it, so the results are always consistent with each other:
  GET /api/career/best-job     -> the best job title
  GET /api/career/top-jobs     -> exactly 5 ranked jobs with 0-100 match scores
  GET /api/career/explanation  -> why the best job was chosen (SHAP + plain language)
  GET /api/career/contrast   -> "Why not X?": the best job compared with any chosen occupation
  GET /api/career/goal       -> dream-career plan: skill steps that would make a chosen job #1
  GET /api/career/explanation-quality -> exactness, sparsity and faithfulness of the SHAP explanation
  GET /api/career/market-fit -> each recommended career's fit next to live job demand and salaries
  GET /api/career/transition -> career map: stepping-stone careers from the best match to a goal career
  GET /api/career/effort     -> score gain per hour of learning (Component 04 hour rule)
  POST /api/career/sandbox   -> change several skills at once and re-rank all careers
  GET /api/career/narrative  -> plain-language explanation with every statement verified against SHAP
  POST /api/career/interest-fit / knowledge-fit -> separate RIASEC-interest and domain-knowledge fit
  GET /api/career/occupations -> every eligible occupation (code + title) for the job picker
  GET /api/career/insights     -> what-if actions, confidence-aware score ranges, explanation stability
Pass ?candidate_id=... with the user's login token to use their real CV profile.
"""
from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from . import contrast, manual_skills, market_fit, onet_fit, personality_xai, service
from .explanation_text import explanation_details
from .schemas import (BestJobResponse, ContrastResponse, ErrorResponse, ExplanationResponse, GoalResponse, InsightsResponse,
                      OccupationsResponse, QualityResponse, TopJobsResponse)

router = APIRouter(prefix="/api/career", tags=["Explainable Career Recommendation"])
ERRORS = {502: {"model": ErrorResponse, "description": "Invalid or unavailable upstream profile"},
          504: {"model": ErrorResponse, "description": "Upstream profile timeout"},
          500: {"model": ErrorResponse, "description": "Inference failure"}}

def _mode(result, **extra):
    """Fields added only when they apply, so the standard response contract stays unchanged:
    experience mode (CV matched from job titles and knowledge) and the student's own personality result."""
    out = {"soft_source": result["soft_source"]} if result.get("soft_source") in ("component02", "skipped") else {}
    if result.get("mode") != "experience":
        return out
    return {**out, "mode": "experience", "evidence": result.get("evidence"), **extra}


@router.get("/test")
def test_component():
    return {"component": "Explainable Career Recommendation", "status": "working"}

@router.get("/best-job", response_model=BestJobResponse, response_model_exclude_unset=True, responses=ERRORS,
            summary="Get the highest-ranked job name and model metadata")
async def best_job(request: Request, candidate_id: str | None = Query(default=None, min_length=1)):
    result = await service.recommend(request, candidate_id)
    fields = ["candidate_id", "onet_version", "model_type", "score_meaning", "eligible_occupations", "unrecognised_skills"]
    return {**{key: result[key] for key in fields}, "best_job": result["best_job"]["job_title"], **_mode(result)}

@router.get("/top-jobs", response_model=TopJobsResponse, response_model_exclude_unset=True, responses=ERRORS,
            summary="Get exactly five ranked jobs including the best match")
async def top_jobs(request: Request, candidate_id: str | None = Query(default=None, min_length=1)):
    result = await service.recommend(request, candidate_id)
    fields = ["candidate_id", "onet_version", "model_type", "score_meaning", "eligible_occupations", "unrecognised_skills"]
    jobs = [result["best_job"], *result["alternative_jobs"]]
    return {
        **{key: result[key] for key in fields},
        "jobs": [{"ranking": job["rank"], "job": job["job_title"], "score": job["match_score_0_to_100"]} for job in jobs],
        **_mode(result),
    }

@router.get("/explanation", response_model=ExplanationResponse, response_model_exclude_unset=True, responses=ERRORS,
            summary="Get the top job's SHAP-based explanation",
            description="Returns five model metadata fields and the exported explanation text for the highest-ranked job.")
async def explanation(request: Request, candidate_id: str | None = Query(default=None, min_length=1)):
    result = await service.recommend(request, candidate_id)
    fields = ["candidate_id", "onet_version", "model_type", "score_meaning", "eligible_occupations"]
    return {**{key: result[key] for key in fields}, "explanation": result["best_job"]["explanation"],
            **explanation_details(result["best_job"], result["eligible_occupations"]),
            **_mode(result, evidence_sentences=result["best_job"].get("evidence_sentences", []))}

@router.get("/insights", response_model=InsightsResponse, responses=ERRORS,
            summary="Get actionable what-if changes, confidence-aware score ranges and explanation stability",
            description=("Re-runs the same saved model to answer: which single skill change raises the best match most, "
                         "what would make each alternative the best match, how stable the ranking is under the CV "
                         "evidence confidence from Component 1, and how stable the SHAP explanation is. "
                         "Slower than the three core endpoints (about 60 model passes); load it after them."))
async def insights(request: Request, candidate_id: str | None = Query(default=None, min_length=1)):
    result = await service.recommend_with_insights(request, candidate_id)
    fields = ["candidate_id", "onet_version", "model_type", "score_meaning", "eligible_occupations"]
    return {**{key: result[key] for key in fields}, "best_job": result["best_job"]["job_title"],
            "counterfactuals": result["counterfactuals"], "uncertainty": result["uncertainty"],
            "explanation_stability": result["explanation_stability"],
            "insight_meaning": ("Derived by re-scoring the unchanged prototype matcher; all numbers describe the "
                                "model's behaviour, not validated career outcomes.")}


@router.get("/occupations", response_model=OccupationsResponse,
            summary="List every eligible occupation (O*NET-SOC code and title) for the job picker")
def occupations():
    items = contrast.occupations()
    return {"count": len(items), "occupations": items}

@router.get("/contrast", response_model=ContrastResponse,
            responses={**ERRORS, 404: {"model": ErrorResponse, "description": "Unknown occupation code"},
                       409: {"model": ErrorResponse, "description": "The chosen job is already the best match"}},
            summary='"Why not X?": why the best job outranks a chosen occupation, and what would flip it',
            description=("Exact SHAP difference between the best job and the chosen job on the same saved model (the "
                         "per-factor differences add up to the score gap), the skills each job uses, and the single "
                         "skill changes / short path that would make the chosen job rank above the best match."))
async def contrast_job(request: Request, job: str = Query(min_length=1, description="O*NET-SOC code, e.g. 15-2051.00"),
                       candidate_id: str | None = Query(default=None, min_length=1)):
    result = await service.recommend_with_contrast(request, candidate_id, job)
    fields = ["candidate_id", "onet_version", "model_type", "score_meaning", "eligible_occupations"]
    return {**{key: result[key] for key in fields}, **result["contrast"]}


META = ["candidate_id", "onet_version", "model_type", "score_meaning", "eligible_occupations"]

@router.get("/goal", response_model=GoalResponse,
            responses={**ERRORS, 404: {"model": ErrorResponse, "description": "Unknown occupation code"}},
            summary="Dream-career goal mode: how far a chosen job is from #1 and a step-by-step skill plan to get there",
            description=("Greedy search of up to six single skill changes; after every step all occupations are re-scored "
                         "with the saved model, so each projected score and rank is exact for the prototype."))
async def career_goal(request: Request, job: str = Query(min_length=1, description="O*NET-SOC code, e.g. 29-1215.00"),
                      candidate_id: str | None = Query(default=None, min_length=1)):
    result = await service.recommend_with_goal(request, candidate_id, job)
    return {**{key: result[key] for key in META}, **result["extra"]}

@router.get("/explanation-quality", response_model=QualityResponse, responses=ERRORS,
            summary="Quantitative quality of the SHAP explanation: exactness, sparsity, deletion faithfulness, ablation agreement")
async def explanation_quality(request: Request, candidate_id: str | None = Query(default=None, min_length=1)):
    result = await service.recommend_with_quality(request, candidate_id)
    return {**{key: result[key] for key in META}, **result["extra"]}

@router.get("/market-fit", responses=ERRORS,
            summary="Fit vs market demand: each recommended career's match score next to live job-board demand and salaries",
            description=("Fit (prototype model score) and demand (Market Pulse listings, demand rank, 7-day new postings and "
                         "disclosed salaries for Sri Lanka, remote and global) side by side; they are never combined."))
async def market_fit_view(request: Request, candidate_id: str | None = Query(default=None, min_length=1)):
    result = await service.recommend(request, candidate_id)
    jobs = [{"ranking": job["rank"], "job": job["job_title"], "score": job["match_score_0_to_100"]}
            for job in [result["best_job"], *result["alternative_jobs"]]]
    body = await run_in_threadpool(market_fit.compute_market_fit, jobs)
    return {**{key: result[key] for key in META}, **body}


def _extra(result):
    extra = result["extra"]
    if isinstance(extra, dict) and extra.get("error"):
        raise HTTPException(422, extra["error"])
    return {**{key: result[key] for key in META}, **extra}


@router.get("/transition", responses={**ERRORS, 404: {"model": ErrorResponse}},
            summary="Career transition map: stepping-stone careers between the best match and a goal career")
async def career_transition(request: Request, job: str = Query(min_length=1), candidate_id: str | None = Query(default=None, min_length=1)):
    return _extra(await service.recommend_with_transition(request, candidate_id, job))


@router.get("/effort", responses={**ERRORS, 404: {"model": ErrorResponse}},
            summary="Effort-aware plan: model score gain per hour of learning, using Component 04's hour rule")
async def career_effort(request: Request, job: str | None = Query(default=None, min_length=1),
                        candidate_id: str | None = Query(default=None, min_length=1)):
    return _extra(await service.recommend_with_effort(request, candidate_id, job))


class SkillChange(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    level: float = Field(ge=0, le=5)


class SandboxInput(BaseModel):
    changes: list[SkillChange] = Field(default_factory=list, max_length=40)


@router.post("/sandbox", responses=ERRORS, summary="Skill sandbox: set several skill levels and re-rank every career")
async def career_sandbox(body: SandboxInput, request: Request, candidate_id: str | None = Query(default=None, min_length=1)):
    return _extra(await service.recommend_with_sandbox(request, candidate_id, [c.model_dump() for c in body.changes]))


@router.get("/narrative", responses=ERRORS, summary="Plain-language explanation, every statement checked against SHAP")
async def career_narrative(request: Request, candidate_id: str | None = Query(default=None, min_length=1)):
    return _extra(await service.recommend_with_narrative(request, candidate_id))


class TraitsInput(BaseModel):
    traits: dict[str, float] | None = Field(default=None, description=(
        "Component 02 Big Five: OPN, CON, EXT, AGR, NEU as P(high) 0-1. Leave out to use the student's own saved "
        "Personality analysis result."))


@router.post("/interest-fit", responses=ERRORS, summary="Personality-interest (RIASEC) fit, estimated from Component 02 traits")
async def career_interest_fit(body: TraitsInput, request: Request, candidate_id: str | None = Query(default=None, min_length=1)):
    missing = [t for t in onet_fit.TRAITS if body.traits is not None and (t not in body.traits or not 0 <= body.traits[t] <= 1)]
    if missing:
        raise HTTPException(422, f"Traits must include {', '.join(onet_fit.TRAITS)} between 0 and 1 (missing or invalid: {', '.join(missing)})")
    return _extra(await service.recommend_with_interests(request, candidate_id, body.traits))


class KnowledgeInput(BaseModel):
    areas: list[str] = Field(min_length=1, max_length=33)


@router.get("/knowledge-areas", summary="The 33 O*NET knowledge areas a student can choose from")
def career_knowledge_areas():
    return {"areas": onet_fit.knowledge_areas()}


@router.post("/knowledge-fit", responses=ERRORS, summary="Domain-knowledge fit for chosen O*NET knowledge areas")
async def career_knowledge_fit(body: KnowledgeInput, request: Request, candidate_id: str | None = Query(default=None, min_length=1)):
    return _extra(await service.recommend_with_knowledge(request, candidate_id, body.areas))


@router.get("/tools", summary="Search the O*NET technology catalogue (for adding tools that were not found in the CV)")
def career_tools(q: str = Query(min_length=2, max_length=80)):
    return {"tools": manual_skills.search_tools(q)}


class PersonalityWhatIf(BaseModel):
    traits: dict[str, float] | None = Field(default=None, description="Optional what-if Big Five values (OPN, CON, EXT, AGR, NEU, 0-1)")


@router.post("/personality-xai", responses=ERRORS,
             summary="Personality XAI: exact SHAP and LIME over the student's Big Five traits for the top 5 careers",
             description=("How each Big Five trait (Component 2) moved each recommended career's score versus a neutral personality, "
                          "with exact Shapley values and a LIME surrogate side by side, their agreement, and the trait -> soft-skill flow. "
                          "Optional `traits` re-scores a what-if personality."))
async def career_personality_xai(request: Request, body: PersonalityWhatIf | None = None,
                                 candidate_id: str | None = Query(default=None, min_length=1)):
    override = (body.traits if body else None) or None
    if override and any(k not in personality_xai.TRAITS or not 0 <= v <= 1 for k, v in override.items()):
        raise HTTPException(422, "What-if traits must be OPN, CON, EXT, AGR or NEU with values from 0 to 1")
    return _extra(await service.recommend_with_personality_xai(request, candidate_id, override))
