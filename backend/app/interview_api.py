"""
Interview session management and real-time evaluation APIs.
"""
import uuid
from datetime import datetime
from typing import List, Optional, Dict
from fastapi import HTTPException
from pydantic import BaseModel

from .models import (
    InterviewSession,
    InterviewTranscript,
    CompetencyScore,
    InterviewInsight,
    AnswerEvaluation
)
from .interview_evaluator import evaluate_answer_with_ai, generate_contextual_insight
from .storage import candidates_store, interview_sessions


class CreateInterviewRequest(BaseModel):
    """Request to create a new interview session."""
    candidate_id: str
    interviewer_name: str = "Interviewer"


class SubmitAnswerRequest(BaseModel):
    """Request to submit and evaluate a candidate answer."""
    answer_text: str
    question: str


class UpdateSessionRequest(BaseModel):
    """Request to update interview session."""
    status: Optional[str] = None
    notes: Optional[str] = None


def get_candidate_profile(candidate_id: str):
    """Get candidate profile from candidates_store."""
    for candidate in candidates_store:
        if candidate['profile'].id == candidate_id:
            return candidate['profile']
    return None


def create_interview_session(candidate_id: str, interviewer_name: str) -> InterviewSession:
    """Create a new interview session."""
    # Verify candidate exists
    profile = get_candidate_profile(candidate_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    session_id = str(uuid.uuid4())[:12]
    session = InterviewSession(
        id=session_id,
        candidate_id=candidate_id,
        interviewer_name=interviewer_name,
        status="scheduled"
    )
    
    interview_sessions[session_id] = session
    return session


def start_interview(session_id: str) -> InterviewSession:
    """Start an interview session."""
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Interview session not found")
    
    session = interview_sessions[session_id]
    session.status = "in_progress"
    session.start_time = datetime.now().isoformat()
    
    return session


def submit_answer(session_id: str, answer_text: str, question: str) -> AnswerEvaluation:
    """
    Submit a candidate answer and get real-time evaluation.
    This is the core real-time evaluation function.
    """
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Interview session not found")
    
    session = interview_sessions[session_id]
    if session.status != "in_progress":
        raise HTTPException(status_code=400, detail="Interview is not in progress")
    
    # Get candidate profile
    profile = get_candidate_profile(session.candidate_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Candidate profile not found")
    
    # Build conversation history
    conversation_history = []
    for transcript in session.transcript:
        if transcript.speaker == "interviewer":
            conversation_history.append({"question": transcript.text})
        elif transcript.speaker == "candidate":
            if conversation_history:
                conversation_history[-1]["answer"] = transcript.text
    
    # Evaluate answer
    evaluation = evaluate_answer_with_ai(
        answer_text=answer_text,
        question=question,
        candidate_profile=profile,
        conversation_history=conversation_history
    )
    
    # Add contextual insights from resume
    contextual_insights = generate_contextual_insight(answer_text, profile, question)
    evaluation.insights.extend(contextual_insights)
    
    # Update session with transcript
    session.transcript.append(InterviewTranscript(
        timestamp=datetime.now().isoformat(),
        speaker="candidate",
        text=answer_text
    ))
    
    # Update competency scores (aggregate with existing)
    update_competency_scores(session, evaluation.competency_scores)
    
    # Add insights
    session.insights.extend(evaluation.insights)
    
    # Update current question
    session.current_question = None
    
    return evaluation


def ask_question(session_id: str, question: str) -> InterviewSession:
    """Add a question to the interview transcript."""
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Interview session not found")
    
    session = interview_sessions[session_id]
    session.transcript.append(InterviewTranscript(
        timestamp=datetime.now().isoformat(),
        speaker="interviewer",
        text=question
    ))
    session.current_question = question
    
    return session


def update_competency_scores(session: InterviewSession, new_scores: List[CompetencyScore]):
    """Update competency scores by aggregating with existing scores."""
    score_dict = {score.competency: score for score in session.competency_scores}
    
    for new_score in new_scores:
        if new_score.competency in score_dict:
            # Weighted average: existing score 60%, new score 40%
            existing = score_dict[new_score.competency]
            aggregated_score = (existing.score * 0.6) + (new_score.score * 0.4)
            score_dict[new_score.competency] = CompetencyScore(
                competency=new_score.competency,
                score=aggregated_score,
                evidence=f"{existing.evidence} | {new_score.evidence}",
                confidence=max(existing.confidence, new_score.confidence)
            )
        else:
            score_dict[new_score.competency] = new_score
    
    session.competency_scores = list(score_dict.values())


def end_interview(session_id: str) -> InterviewSession:
    """End an interview session."""
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Interview session not found")
    
    session = interview_sessions[session_id]
    session.status = "completed"
    session.end_time = datetime.now().isoformat()
    
    return session


def get_interview_session(session_id: str) -> InterviewSession:
    """Get interview session by ID."""
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Interview session not found")
    return interview_sessions[session_id]


def get_candidate_interviews(candidate_id: str) -> List[InterviewSession]:
    """Get all interview sessions for a candidate."""
    return [session for session in interview_sessions.values() if session.candidate_id == candidate_id]

