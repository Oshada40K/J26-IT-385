"""Response contracts preserve the exported score and SHAP fields.

Pydantic models that validate every input and output. Bad data (e.g. a skill level
outside 0-5, or an empty candidate ID) is rejected with an error instead of producing
a wrong recommendation. They also generate the API documentation at /docs.
"""
from typing import Annotated, Literal
from pydantic import BaseModel, Field

class Skill(BaseModel):
    name: Annotated[str, Field(min_length=1)]
    level: Annotated[float, Field(strict=True, ge=0, le=5, allow_inf_nan=False)]
    evidence: str | None = None

class Profile(BaseModel):
    schema_version: Literal["1.0"]
    candidate_id: Annotated[str, Field(min_length=1)]

class TechnicalProfile(Profile):
    technical_skills: Annotated[list[Skill], Field(min_length=1)]

class AssessmentSkill(BaseModel):
    name: Annotated[str, Field(min_length=1)]
    level: Annotated[float, Field(strict=True, ge=1, le=5, allow_inf_nan=False)]
    confidence: Literal['low', 'medium', 'high']
    status: str
    reason: str
    evidence: list[dict]

class TechnicalAssessment(BaseModel):
    assessment_method: Literal['cv_evidence_rubric_v1']
    model_version: Annotated[str, Field(min_length=1)]
    candidate_id: Annotated[str, Field(min_length=1)]
    assessment_id: Annotated[str, Field(min_length=1)]
    status: Literal['completed']
    skills: Annotated[list[AssessmentSkill], Field(min_length=1)]

class SoftProfile(Profile):
    soft_skills: Annotated[list[Skill], Field(min_length=1)]

class ShapFactor(BaseModel):
    feature: str
    meaning: str
    feature_value: float
    shap_score_points: float

class MatchedTechnology(BaseModel):
    technology: str
    candidate_level_0_to_5: float

class RankedJob(BaseModel):
    rank: int
    recommendation: str
    onet_soc_code: str
    job_title: str
    match_score_0_to_100: float = Field(description="Clipped prototype skill-evidence score; not a hiring probability.")
    raw_model_score: float
    direct_policy_score: float
    score_was_clipped: bool
    onet_url: str
    soft_evidence_importance_coverage: float
    matched_technologies: list[MatchedTechnology]
    unobserved_in_demand_technology_examples: list[str]
    explanation: str
    shap_baseline: float
    positive_shap_factors: list[ShapFactor]
    negative_shap_factors: list[ShapFactor]
    all_shap_factors: list[ShapFactor]

class Metadata(BaseModel):
    candidate_id: str
    onet_version: str
    model_type: str
    score_meaning: str
    eligible_occupations: int
    unrecognised_skills: list[str]
    mapping_audit: list[dict]

class BestJobResponse(BaseModel):
    soft_source: Literal["component02", "skipped"] | None = Field(default=None, description="Present when the soft skills come from the candidate's own Component 2 assessment (else the sample profile)")
    evidence: dict | None = Field(default=None, description="Job titles and knowledge areas found in the CV (experience mode only)")
    mode: Literal["experience"] | None = Field(default=None, description="Present only as \"experience\" when the CV names no tools and careers were matched from job titles and knowledge")
    candidate_id: str
    onet_version: str
    model_type: str
    score_meaning: str
    eligible_occupations: int
    unrecognised_skills: list[str]
    best_job: str = Field(description="Name of the highest-ranked job.")

class TopJob(BaseModel):
    ranking: Annotated[int, Field(ge=1, le=5)]
    job: str
    score: float = Field(ge=0, le=100, description="Prototype skill-evidence match score from 0 to 100; not a hiring probability.")

class TopJobsResponse(BaseModel):
    soft_source: Literal["component02", "skipped"] | None = Field(default=None, description="Present when the soft skills come from the candidate's own Component 2 assessment (else the sample profile)")
    mode: Literal["experience"] | None = Field(default=None, description="Present only as \"experience\" when the CV names no tools and careers were matched from job titles and knowledge")
    candidate_id: str
    onet_version: str
    model_type: str
    score_meaning: str
    eligible_occupations: int
    unrecognised_skills: list[str]
    jobs: Annotated[list[TopJob], Field(min_length=5, max_length=5)]

class ExplanationFactor(BaseModel):
    label: str
    points: float
    effect: Literal["positive", "negative"]

class ExplanationResponse(BaseModel):
    soft_source: Literal["component02", "skipped"] | None = Field(default=None, description="Present when the soft skills come from the candidate's own Component 2 assessment (else the sample profile)")
    evidence_sentences: list[str] | None = Field(default=None, description="CV sentences behind the best job (experience mode only)")
    mode: Literal["experience"] | None = Field(default=None, description="Present only as \"experience\" when the CV names no tools and careers were matched from job titles and knowledge")
    candidate_id: str
    onet_version: str
    model_type: str
    score_meaning: str
    eligible_occupations: int
    explanation: str = Field(description="Exported SHAP-based explanation for the highest-ranked job only.")
    friendly_explanation: list[str] = Field(description="Plain-language reasons for the highest-ranked job, derived from the same SHAP output.")
    key_reasons: list[str] = Field(description="The SHAP-derived reasons only, without the summary, matched-skill and learning sentences.")
    match_score: float = Field(description="Displayed 0-100 match score of the highest-ranked job.")
    matched_technologies: list[str] = Field(description="Candidate technologies used in the highest-ranked job, strongest first.")
    skills_to_learn: list[str] = Field(description="In-demand technologies for the job that the candidate has not shown.")
    factors: list[ExplanationFactor] = Field(description="Top SHAP contributions with plain-language labels.")

class CounterfactualAction(BaseModel):
    action: Literal["learn", "improve"]
    technology: str
    from_level: float = Field(description="Current level on the 0-5 scale; 0 means not shown on the CV.")
    to_level: float = Field(description="Level assumed after the action.")
    new_score: float = Field(description="Re-scored 0-100 match for the target job after this single change.")
    score_gain: float = Field(description="new_score minus the current score; a model delta, not a guarantee.")
    new_rank: int = Field(ge=1, description="Rank of the target job among all eligible occupations after the change.")
    rank_change: int = Field(description="Positive means the job moved up the ranking.")
    becomes_best: bool


class AlternativeCounterfactual(BaseModel):
    ranking: int
    job: str
    score: float
    gap_to_best: float
    best_action: CounterfactualAction | None
    reaches_rank_1: bool = Field(description="True if the single best action alone makes this job the best match.")


class RunnerUpPath(BaseModel):
    job: str
    steps: list[CounterfactualAction]
    reaches_rank_1: bool


class Counterfactuals(BaseModel):
    target: str = Field(description="The best job the actions are evaluated for.")
    baseline_score: float
    learn_level: float = Field(description="Proficiency assumed for a newly learned technology.")
    actions: list[CounterfactualAction] = Field(description="Single skill changes, largest gain first.")
    alternatives: list[AlternativeCounterfactual]
    path_to_runner_up: RunnerUpPath | None
    meaning: str


class JobUncertainty(BaseModel):
    ranking: int
    job: str
    score: float = Field(description="Displayed point score.")
    mean: float
    sd: float
    low: float = Field(description="5th percentile of the sampled scores.")
    high: float = Field(description="95th percentile of the sampled scores.")
    top1_probability: Annotated[float, Field(ge=0, le=1)]
    top5_probability: Annotated[float, Field(ge=0, le=1)]


class Uncertainty(BaseModel):
    samples: int
    method: str
    confidence_counts: dict[str, int]
    confidence_source: str
    jobs: list[JobUncertainty]
    stability: Literal["high", "moderate", "low"]
    stability_meaning: str


class ExplanationStability(BaseModel):
    samples: int
    top_factor_agreement: Annotated[float, Field(ge=0, le=1)]
    mean_top3_overlap: Annotated[float, Field(ge=0, le=1)]
    mean_abs_point_change: float
    label: Literal["high", "moderate", "low"]
    meaning: str


class InsightsResponse(BaseModel):
    candidate_id: str
    onet_version: str
    model_type: str
    score_meaning: str
    eligible_occupations: int
    best_job: str
    counterfactuals: Counterfactuals
    uncertainty: Uncertainty
    explanation_stability: ExplanationStability
    insight_meaning: str


class ContrastFactor(BaseModel):
    label: str
    feature: str
    best_points: float = Field(description="SHAP points this feature adds to the best job's score.")
    target_points: float = Field(description="SHAP points this feature adds to the chosen job's score.")
    difference: float = Field(description="best_points minus target_points; positive favours the best job.")
    favours: Literal["best", "target"]
    best_value: float
    target_value: float


class ContrastMove(BaseModel):
    action: Literal["learn", "improve"]
    technology: str
    from_level: float
    to_level: float
    new_score: float = Field(description="Chosen job's re-scored 0-100 match after this single change.")
    score_gain: float
    new_rank: int = Field(ge=1)
    rank_change: int
    new_gap: float = Field(description="Best job's new score minus the chosen job's new score.")
    overtakes_best: bool = Field(description="True if the chosen job now ranks above the current best match.")
    becomes_best: bool


class ContrastPath(BaseModel):
    steps: list[ContrastMove]
    overtakes_best: bool


class ContrastSkills(BaseModel):
    used_by_both: list[str]
    used_only_by_target: list[str]
    missing_in_demand_for_target: list[str]


class ContrastResponse(BaseModel):
    candidate_id: str
    onet_version: str
    model_type: str
    score_meaning: str
    eligible_occupations: int
    best_job: str
    best_code: str
    target_job: str
    target_code: str
    best_score: float
    target_score: float
    target_rank: int = Field(ge=1)
    score_gap: float
    raw_gap: float
    scores_clipped: bool
    factors: list[ContrastFactor] = Field(description="Largest differences first; they add up to raw_gap.")
    skills: ContrastSkills
    moves: list[ContrastMove]
    path: ContrastPath
    meaning: str


class Occupation(BaseModel):
    code: str
    title: str


class OccupationsResponse(BaseModel):
    count: int
    occupations: list[Occupation]


class GoalStep(BaseModel):
    action: Literal["learn", "improve"]
    technology: str
    in_demand: bool
    from_level: float
    to_level: float
    new_score: float
    score_gain: float
    new_rank: int = Field(ge=1)
    rank_change: int
    gap_to_top: float = Field(description="Points still behind the #1 job after this step (0 once it leads).")
    leader: str = Field(description="The job ranked #1 after this step, other than the goal job.")
    reaches_rank_1: bool


class GoalPoint(BaseModel):
    score: float
    rank: int = Field(ge=1)


class GoalStart(GoalPoint):
    leader: str
    gap_to_top: float


class GoalResponse(BaseModel):
    candidate_id: str
    onet_version: str
    model_type: str
    score_meaning: str
    eligible_occupations: int
    target_job: str
    target_code: str
    best_job: str
    is_best: bool
    start: GoalStart
    steps: list[GoalStep]
    reaches_rank_1: bool
    final: GoalPoint
    max_steps: int
    meaning: str
    note: str | None = Field(default=None, description="Set in experience mode, where no skill plan can be computed")
    knowledge_gaps: list[str] = Field(default_factory=list)


class JobQuality(BaseModel):
    job: str
    score: float
    additivity_error: float
    features: int
    features_for_80: int
    features_for_90: int
    top3_share: float
    deletion_drop_shap: float
    deletion_drop_random: float
    deletion_win_rate: Annotated[float, Field(ge=0, le=1)]
    deletion_curve_shap: list[float]
    deletion_curve_random: list[float]
    ablation_spearman: float


class QualityResponse(BaseModel):
    candidate_id: str
    onet_version: str
    model_type: str
    score_meaning: str
    eligible_occupations: int
    best: JobQuality
    top5_mean: dict[str, float]
    random_orders: int
    deletion_k: int
    reference: str
    meaning: str


class ErrorResponse(BaseModel):
    detail: str
