# Owner: Dewmi - Component 04.
# Request/response schemas for the C4 Career Readiness Assessment form.
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

LearningMethod = Literal[
    "online_courses", "video_tutorials", "reading", "hands_on_projects",
    "interactive_exercises", "instructor_led", "group_learning", "other",
]
WeeklyHours = Literal["1-3", "4-6", "7-10", "11-15", "15+"]
CareerSource = Literal["c3", "student_selected_legacy"]


class Career(BaseModel):
    career_id: str
    career_name: str


class C1Skill(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    level: float | None = Field(default=None, ge=0, le=5)


class QuestionRequest(BaseModel):
    # The career is decided on the server from Component 03 (c3_link.py). career_id / career_name are optional and
    # only accepted when they name that same career (otherwise 409); older clients that still send them keep working.
    career_id: str | None = None
    career_name: str | None = None
    c1_skills: list[C1Skill] = Field(default_factory=list, max_length=200)


class AssessmentSkill(BaseModel):
    skill_id: str
    skill_name: str
    skill_level: str
    in_cv: bool
    career_requirement: bool


class QuestionResponse(BaseModel):
    career_id: str
    career_name: str
    skills: list[AssessmentSkill]


class SkillRating(BaseModel):
    skill_id: str
    # 1-5 confidence rating; null means "Not studied" (the format c4_engine expects).
    rating: int | None = Field(ge=1, le=5)


class Preferences(BaseModel):
    learning_methods: list[LearningMethod] = Field(min_length=1)
    learning_methods_other: str | None = Field(default=None, max_length=200)
    weekly_hours: WeeklyHours

    @model_validator(mode="after")
    def other_needs_text(self):
        if "other" in self.learning_methods and not (self.learning_methods_other or "").strip():
            raise ValueError("Describe your other learning method.")
        return self


class Experience(BaseModel):
    num_projects: int = Field(ge=0, le=1000)
    num_certifications: int = Field(ge=0, le=1000)
    num_internships: int = Field(ge=0, le=1000)


class AssessmentSubmission(BaseModel):
    candidate_id: str | None = None
    career_id: str | None = None          # optional: the server uses Component 03's career; a different one -> 409
    confidence: list[SkillRating] = Field(min_length=1, max_length=15)
    preferences: Preferences
    experience: Experience

    @field_validator("confidence")
    @classmethod
    def unique_skills(cls, value):
        if len({item.skill_id for item in value}) != len(value):
            raise ValueError("Each skill can only be rated once.")
        return value


class AssessmentSaved(BaseModel):
    assessment_id: str
    candidate_id: str | None
    career_id: str
    career_name: str
    submitted_at: str
    readiness_score: float | None = None
    previous_assessment_id: str | None = None
    status: Literal["submitted"] = "submitted"
    career_source: CareerSource = "student_selected_legacy"
    c3_snapshot: dict | None = None


class AssessmentRecord(BaseModel):
    assessment_id: str
    candidate_id: str | None
    career_id: str
    career_name: str
    submitted_at: str
    readiness_score: float | None = None
    previous_assessment_id: str | None = None
    form: dict
    career_source: CareerSource = "student_selected_legacy"
    c3_snapshot: dict | None = None


class C3Job(BaseModel):
    rank: int
    onet_soc_code: str
    job_title: str
    score: float
    supported: bool                       # C4 has a roadmap for this career
    selected: bool                        # the career C4 builds the roadmap for


class RecommendedCareer(BaseModel):
    """GET /api/roadmap/assessment/recommended-career: the target career decided from Component 03."""
    career_id: str
    career_name: str
    c3_rank: int
    c3_score: float | None = None
    c3_top1: C3Job
    top1_supported: bool
    fallback_used: bool
    fallback_reason: str | None = None
    rule: Literal["top5_supported", "strict_top1"]
    onet_version: str | None = None
    model_type: str | None = None
    retrieved_at: str | None = None
    jobs: list[C3Job]


class SavedCareer(BaseModel):
    career_id: str
    career_name: str
    career_source: CareerSource
    c3_rank: int | None = None
    c3_score: float | None = None


class CareerCheck(BaseModel):
    """GET /api/roadmap/assessment/{id}/career-check. Never changes the assessment."""
    assessment_id: str
    changed: bool                         # C03 now selects a different career than the saved one
    legacy: bool                          # saved before the career came from Component 03
    saved: SavedCareer
    current: RecommendedCareer
    message: str | None = None


# Analysis response (GET /api/roadmap/analysis/{id}). extra="allow" keeps every existing field;
# only the new skill-gap fields are declared here.
class SkillGapItem(BaseModel):
    model_config = ConfigDict(extra="allow")
    skill_id: str
    skill_name: str
    status: Literal["unverified", "gap", "review", "met", "ok"] | None = None
    message: str | None = None
    evidence_status: Literal["none", "pending", "provisional", "verified", "rejected"] | None = None
    evidence_source: str | None = None


class SkillGaps(BaseModel):
    model_config = ConfigDict(extra="allow")
    skills: list[SkillGapItem] = Field(default_factory=list)


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(extra="allow")
    skill_gaps: SkillGaps | None = None


# Optional proof for a claimed skill (POST /api/roadmap/evidence).
class EvidenceSubmission(BaseModel):
    """Sent as multipart/form-data (with "file" for certificate_file) or JSON. "type" is the original
    field name; "proof_type" is accepted too. Detailed checks (https, GitHub URL, file type/size) are
    in evidence_check.validate_submission and return 400 with a clear message."""
    candidate_id: str | None = None
    skill_id: str = Field(min_length=1, max_length=20)
    type: str | None = None
    proof_type: str | None = None
    url: str | None = Field(default=None, max_length=500)
    description: str | None = Field(default=None, max_length=500)
    resource_id: str | None = Field(default=None, max_length=20)   # certificates only: the dataset course it is from


class EvidenceCheck(BaseModel):
    """One automatic check, in simple English for the student."""
    check: str
    result: Literal["passed", "failed", "not_checked"]
    detail: str | None = None


class EvidenceRecord(BaseModel):
    evidence_id: str
    candidate_id: str
    skill_id: str
    type: str
    url: str
    status: Literal["none", "pending", "provisional", "verified", "rejected"]
    submitted_at: str
    proof_type: str | None = None
    skill_name: str | None = None
    file_name: str | None = None
    description: str | None = None
    provisional_level: float | None = None
    verified_level: float | None = None
    status_reason: str | None = None      # one sentence: why the proof has this status
    check_details: list[EvidenceCheck] = Field(default_factory=list)
    can_recheck: bool = False             # "Check again" is allowed (links not yet decided)
    reviewed_at: str | None = None
    review_note: str | None = None
    created_at: str | None = None
    stored_status: str | None = None      # the status as stored; "status" is how the system counts the proof now
    usable_level: float | None = None     # the level (0-5) this proof adds now (None: nothing)
    resource_id: str | None = None        # certificates: the linked dataset course or certification
    certificate: dict | None = None       # certificates: label, check state, stage, lock (certificate_check.view)
    check_result: dict | None = None      # after a certificate check (POST .../certificate-check only)
    analysis: dict | None = None          # regenerated roadmap after this change (POST only)


class CertificateCheckAnswers(BaseModel):
    """POST /api/roadmap/evidence/{evidence_id}/certificate-check - answers: {question_id: option index | [indexes] | text}."""
    answers: dict = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check(self):
        if len(self.answers) > 60 or any(isinstance(v, str) and len(v) > 2000 for v in self.answers.values()):
            raise ValueError("Too many or too long answers")
        return self


class EvidenceReview(BaseModel):
    """POST /api/roadmap/evidence/{evidence_id}/review (only when C4_ALLOW_REVIEW=1)."""
    decision: Literal["approve", "reject"]
    level: int | None = Field(default=None, ge=1, le=3)   # approved level; default and maximum 3/5
    note: str | None = Field(default=None, max_length=500)


class EvidenceDeleted(BaseModel):
    deleted: bool
    evidence_id: str
    analysis: dict | None = None


class LearningAttempt(BaseModel):
    """POST /api/roadmap/learning/{assessment_id}/attempts - one quiz, diagnostic or practical self-check.
    answers: {question_id: option index | [indexes] | text}; for a practical self-check {"rubric": [criterion indexes]}."""
    skill_id: str = Field(min_length=1, max_length=20)
    kind: Literal["quiz", "diagnostic", "practical"]
    topic_id: str | None = Field(default=None, max_length=40)
    scope: Literal["checkpoint", "claim", "test_out"] | None = None
    answers: dict = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check(self):
        if self.kind in ("quiz", "practical") and not self.topic_id:
            raise ValueError("topic_id is required for a quiz or a practical self-check")
        if self.scope == "test_out" and not self.topic_id:
            raise ValueError("topic_id is required to test out of a topic")
        if len(self.answers) > 60 or any(isinstance(v, str) and len(v) > 2000 for v in self.answers.values()):
            raise ValueError("Too many or too long answers")
        return self


class WalkthroughCheck(BaseModel):
    """POST /api/roadmap/learning/{assessment_id}/walkthrough/check - one "What happens next?" step of a guided
    walkthrough (practice only). answer: the index of the chosen option; reveal=true shows the next step instead."""
    skill_id: str = Field(min_length=1, max_length=20)
    topic_id: str = Field(min_length=1, max_length=40)
    check_id: str = Field(min_length=1, max_length=60)
    answer: int | None = None
    reveal: bool = False


class ExerciseCheck(BaseModel):
    """POST /api/roadmap/learning/{assessment_id}/exercises/check - one interactive practice exercise (practice only).
    answer: option / line index (predict_output, find_bug), text (fill_blank) or the lines in the chosen order
    (order_steps). reveal=true asks for the answer and explanation instead of checking."""
    skill_id: str = Field(min_length=1, max_length=20)
    topic_id: str = Field(min_length=1, max_length=40)
    exercise_id: str = Field(min_length=1, max_length=60)
    answer: int | str | list[str] | None = None
    reveal: bool = False

    @model_validator(mode="after")
    def _check(self):
        if isinstance(self.answer, str) and len(self.answer) > 300:
            raise ValueError("The answer is too long")
        if isinstance(self.answer, list) and (len(self.answer) > 20 or any(len(x) > 300 for x in self.answer)):
            raise ValueError("Too many or too long lines")
        return self
