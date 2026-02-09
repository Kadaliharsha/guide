"""
Data models for candidate profiles and scoring.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    """Structured candidate profile extracted from resume."""
    id: str
    name: str
    primary_skills: List[str] = Field(default_factory=list, description="Explicit skills mentioned in resume")
    adjacent_skills: List[str] = Field(default_factory=list, description="Transferable/related skills")
    years_of_experience: float = Field(default=0.0, description="Total years of experience")
    domain_experience: List[str] = Field(default_factory=list, description="Domain-specific experience (e.g., Guidewire modules)")
    raw_text: str = Field(default="", description="Original parsed resume text")
    resume_path: str = Field(default="", description="Path to original resume file")
    location: Optional[str] = Field(default=None, description="Candidate location if mentioned")
    notice_period_days: Optional[int] = Field(default=None, description="Notice period in days if mentioned")
    email: Optional[str] = Field(default=None, description="Candidate email address if extracted from resume")


class AdaptabilityBreakdown(BaseModel):
    """Detailed breakdown of adaptability score components."""
    breadth_of_skills: dict = Field(default_factory=dict, description="Breadth component: {score, max, reason}")
    cross_module_experience: dict = Field(default_factory=dict, description="Cross-module component: {score, max, reason}")
    delivery_experience: dict = Field(default_factory=dict, description="Delivery component: {score, max, reason}")
    integration_experience: dict = Field(default_factory=dict, description="Integration component: {score, max, reason}")


class ScoreBreakdown(BaseModel):
    """Breakdown of scoring components for explainability."""
    direct_match_score: float = Field(ge=0, le=100, description="Score for exact skill matches")
    adjacent_match_score: float = Field(ge=0, le=100, description="Score for transferable skills")
    adaptability_score: float = Field(ge=0, le=100, description="Score for learning potential")
    final_score: float = Field(ge=0, le=100, description="Weighted final score")
    
    # Explanations for each component
    direct_match_explanation: str = ""
    adjacent_match_explanation: str = ""
    adaptability_explanation: str = ""
    
    # Enhanced adaptability breakdown
    adaptability_breakdown: Optional[AdaptabilityBreakdown] = None
    
    # Disclaimer
    disclaimer: str = Field(
        default="⚠️ DISCLAIMER: This is a decision-support tool only. It ranks candidates based on resume analysis; it does NOT automatically select or reject candidates. Final hiring decisions are made by human recruiters.",
        description="Decision support disclaimer"
    )


class FilterResult(BaseModel):
    """Result of hard filter application."""
    status: str = Field(description="PASS, FAIL, or UNKNOWN")
    filter_reasons: List[str] = Field(default_factory=list, description="Reasons for filter result")
    guidewire_track: str = Field(default="Guidewire BA", description="Guidewire BA or Non-Guidewire BA")


class RankedCandidate(BaseModel):
    """Candidate with ranking and scoring information."""
    profile: CandidateProfile
    score_breakdown: ScoreBreakdown
    rank: int
    fit_category: str = Field(description="Strong / Probable / Weak")
    reason: str = Field(description="Short explanation for the ranking")
    adaptability_reason: str = Field(default="", description="Why candidate is adaptable (Toyota analogy)")
    suggested_questions: List[str] = Field(default_factory=list, description="Suggested interview questions")
    filter_result: Optional[FilterResult] = None
    recommended_track: str = Field(default="Guidewire BA", description="Guidewire BA or Non-Guidewire BA")


class HardFilters(BaseModel):
    """ATS-style hard filters that must pass before ranking."""
    guidewire_required: bool = Field(default=True, description="Guidewire experience required")
    min_experience: Optional[float] = Field(default=None, description="Minimum years of experience")
    max_experience: Optional[float] = Field(default=None, description="Maximum years of experience")
    location_required: Optional[str] = Field(default=None, description="Required location (e.g., 'Remote', 'Bangalore')")
    max_notice_period_days: Optional[int] = Field(default=None, description="Maximum notice period in days")


class JobRequirements(BaseModel):
    """Job requirements for matching candidates."""
    required_skills: List[str] = Field(default_factory=list, description="Must-have skills")
    preferred_skills: List[str] = Field(default_factory=list, description="Nice-to-have skills")
    domain_requirements: List[str] = Field(default_factory=list, description="Domain-specific requirements (e.g., Guidewire PolicyCenter)")
    min_experience: Optional[float] = Field(default=None, description="Minimum years of experience")
    hard_filters: Optional[HardFilters] = Field(default=None, description="ATS-style hard filters")


# Guidewire BA Competency Framework
GUIDEWIRE_BA_COMPETENCIES = [
    "Requirements Analysis",
    "Stakeholder Management",
    "Guidewire Configuration",
    "Integration Design",
    "Business Process Mapping",
    "Testing & QA",
    "Documentation",
    "Problem Solving"
]


class CompetencyScore(BaseModel):
    """Score for a specific competency."""
    competency: str
    score: float = Field(ge=0, le=100, description="Score from 0-100")
    evidence: str = Field(default="", description="Evidence from interview answer")
    confidence: float = Field(ge=0, le=1, description="Confidence level 0-1")


class InterviewTranscript(BaseModel):
    """Transcript entry for interview conversation."""
    timestamp: str
    speaker: str = Field(description="interviewer or candidate")
    text: str
    question_id: Optional[str] = None


class InterviewInsight(BaseModel):
    """Real-time insight surfaced during interview."""
    type: str = Field(description="insight, red_flag, suggestion, context")
    message: str
    priority: str = Field(default="medium", description="high, medium, low")
    related_competency: Optional[str] = None


class InterviewSession(BaseModel):
    """Interview session data."""
    id: str
    candidate_id: str
    interviewer_name: str = Field(default="Interviewer")
    status: str = Field(default="scheduled", description="scheduled, in_progress, completed")
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    transcript: List[InterviewTranscript] = Field(default_factory=list)
    competency_scores: List[CompetencyScore] = Field(default_factory=list)
    insights: List[InterviewInsight] = Field(default_factory=list)
    current_question: Optional[str] = None
    notes: str = Field(default="", description="Interviewer notes")


class AnswerEvaluation(BaseModel):
    """Evaluation of a candidate's answer."""
    answer_text: str
    question: str
    competency_scores: List[CompetencyScore]
    insights: List[InterviewInsight]
    follow_up_questions: List[str] = Field(default_factory=list)
    overall_assessment: str = Field(default="", description="Overall assessment of the answer")


class ScheduledInterview(BaseModel):
    """Scheduled interview information."""
    id: str
    candidate_id: str
    candidate_name: str
    interviewer_name: str
    interview_date: str = Field(description="Date in YYYY-MM-DD format")
    interview_time: str = Field(description="Time in HH:MM format")
    interview_type: str = Field(default="Technical", description="Technical, HR, Managerial, etc.")
    status: str = Field(default="scheduled", description="scheduled, completed, cancelled")
    notes: str = Field(default="", description="Additional notes")
    email_sent: bool = Field(default=False, description="Whether email invite was sent")
    created_at: str = Field(default="", description="When interview was scheduled")

