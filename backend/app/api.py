"""
FastAPI endpoints for the recruitment system.
"""
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from pydantic import BaseModel

from .models import CandidateProfile, JobRequirements, RankedCandidate, HardFilters
from .parser import scan_resumes_folder, parse_resume
from .extractor import extract_profile
from .scorer import rank_candidates, DEFAULT_REQUIREMENTS
from .storage import candidates_store
from .filters import apply_hard_filters

# Create FastAPI app instance
app = FastAPI(
    title="RecruitAI API",
    description="AI-assisted recruitment system for ranking and shortlisting candidates",
    version="1.0.0"
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

job_requirements: JobRequirements = DEFAULT_REQUIREMENTS

# Disclaimer text
DISCLAIMER = "⚠️ DISCLAIMER: This is a decision-support tool only. It ranks candidates based on resume analysis; it does NOT automatically select or reject candidates. Final hiring decisions are made by human recruiters."


class ProcessResumesRequest(BaseModel):
    """Request model for processing resumes."""
    folder_path: str = "resumes"
    requirements: Optional[JobRequirements] = None


class ProcessResumesResponse(BaseModel):
    """Response model for processing resumes."""
    message: str
    candidates_processed: int
    total_candidates: int


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "RecruitAI API",
        "version": "1.0.0",
        "endpoints": {
            "POST /process-resumes": "Process resumes from folder",
            "GET /candidates": "Get all ranked candidates",
            "GET /candidates/{id}": "Get candidate by ID"
        }
    }


@app.post("/process-resumes", response_model=ProcessResumesResponse)
async def process_resumes(request: ProcessResumesRequest):
    """
    Process resumes from a folder and rank candidates.
    
    This endpoint:
    1. Scans the specified folder for resume files
    2. Parses each resume (PDF/DOCX)
    3. Extracts candidate profiles
    4. Ranks candidates based on job requirements
    """
    global job_requirements
    
    # Update requirements if provided
    if request.requirements:
        job_requirements = request.requirements
    
    # Resolve folder path (handle relative paths)
    folder_path = request.folder_path
    if not os.path.isabs(folder_path):
        # If relative, resolve relative to backend directory
        backend_dir = Path(__file__).parent.parent
        folder_path = str(backend_dir / folder_path)
    
    # Scan for resumes
    resumes = scan_resumes_folder(folder_path)
    
    if not resumes:
        raise HTTPException(
            status_code=404,
            detail=f"No resume files found in folder: {request.folder_path}"
        )
    
    # Process each resume
    profiles = []
    processed_count = 0
    
    for file_path, filename in resumes:
        try:
            # Parse resume
            resume_text = parse_resume(file_path)
            if not resume_text:
                print(f"Skipping {filename}: Could not parse")
                continue
            
            # Extract profile
            profile = extract_profile(resume_text, file_path)
            profiles.append(profile)
            processed_count += 1
            
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            continue
    
    if not profiles:
        raise HTTPException(
            status_code=500,
            detail="No resumes could be successfully processed"
        )
    
    # Apply hard filters BEFORE ranking
    filter_results = {}
    hard_filters = job_requirements.hard_filters if job_requirements.hard_filters else None
    
    if hard_filters:
        for profile in profiles:
            filter_result = apply_hard_filters(profile, hard_filters)
            filter_results[profile.id] = filter_result
    
    # Rank candidates (only PASS candidates will be ranked)
    ranked, filtered_out = rank_candidates(profiles, job_requirements, filter_results)
    
    # Store results (ranked candidates)
    from .storage import candidates_store as store
    store.clear()
    store.extend(ranked)
    
    # Store filtered out candidates separately
    from .storage import filtered_candidates_store
    filtered_candidates_store.clear()
    filtered_candidates_store.extend(filtered_out)
    
    return ProcessResumesResponse(
        message=f"Successfully processed {processed_count} resumes. {len(ranked)} ranked, {len(filtered_out)} filtered out.",
        candidates_processed=processed_count,
        total_candidates=len(candidates_store)
    )

@app.get("/statistics")
async def get_statistics():
    """
    Get dashboard statistics for candidates.
    Returns counts, distributions, and metrics for visualization.
    """
    from .storage import candidates_store as store, filtered_candidates_store as filtered_store
    
    total_applied = len(store) + len(filtered_store)
    total_ranked = len(store)
    total_filtered = len(filtered_store)
    
    # Fit category distribution
    fit_categories = {"Strong": 0, "Probable": 0, "Weak": 0}
    for c in store:
        if isinstance(c, dict) and 'fit_category' in c:
            category = c['fit_category']
            if category in fit_categories:
                fit_categories[category] += 1
    
    # Track distribution
    track_distribution = {"Guidewire BA": 0, "Non-Guidewire BA": 0}
    for c in store:
        if isinstance(c, dict) and 'recommended_track' in c:
            track = c.get('recommended_track', 'Guidewire BA')
            track_distribution[track] = track_distribution.get(track, 0) + 1
    
    # Score ranges — access final_score correctly whether it's an object or dict
    score_ranges = {"70-100": 0, "50-69": 0, "0-49": 0}
    for c in store:
        if isinstance(c, dict) and 'score_breakdown' in c:
            sb = c['score_breakdown']
            score = sb.final_score if hasattr(sb, 'final_score') else sb.get('final_score', 0)
            if score >= 70:
                score_ranges["70-100"] += 1
            elif score >= 50:
                score_ranges["50-69"] += 1
            else:
                score_ranges["0-49"] += 1
    
    # Experience distribution
    experience_ranges = {"0-2": 0, "3-5": 0, "6-10": 0, "10+": 0}
    for c in store:
        if isinstance(c, dict) and 'profile' in c:
            exp = c['profile'].years_of_experience
            if exp < 3:
                experience_ranges["0-2"] += 1
            elif exp < 6:
                experience_ranges["3-5"] += 1
            elif exp < 10:
                experience_ranges["6-10"] += 1
            else:
                experience_ranges["10+"] += 1
    
    # Top skills frequency
    skill_frequency = {}
    for c in store:
        if isinstance(c, dict) and 'profile' in c:
            for skill in c['profile'].primary_skills[:5]:
                skill_frequency[skill] = skill_frequency.get(skill, 0) + 1
    
    top_skills = sorted(skill_frequency.items(), key=lambda x: x[1], reverse=True)[:10]
    
    return {
        "total_applied": total_applied,
        "total_ranked": total_ranked,
        "total_filtered": total_filtered,
        "fit_categories": fit_categories,
        "track_distribution": track_distribution,
        "score_ranges": score_ranges,
        "experience_ranges": experience_ranges,
        "top_skills": [{"skill": skill, "count": count} for skill, count in top_skills],
        "disclaimer": DISCLAIMER
    }


@app.get("/candidates")
async def get_candidates():
    """
    Get all ranked candidates (PASS filter status).
    
    Returns a list of candidates sorted by rank (best match first).
    Includes disclaimer in response.
    """
    from .storage import candidates_store as store
    
    if not store:
        return {
            "candidates": [],
            "disclaimer": DISCLAIMER,
            "total": 0
        }
    
    # Return simplified view for table
    candidates = []
    for c in store:
        # Ensure c is a dictionary
        if isinstance(c, dict) and 'profile' in c:
            candidates.append({
                "id": c['profile'].id,
                "name": c['profile'].name,
                "rank": c['rank'],
                "final_score": c['score_breakdown'].final_score,
                "fit_category": c['fit_category'],
                "reason": c['reason'],
                "years_of_experience": c['profile'].years_of_experience,
                "primary_skills": c['profile'].primary_skills[:5],  # Top 5 skills
                "recommended_track": c.get('recommended_track', 'Guidewire BA'),
                "filter_status": c.get('filter_result', {}).status if c.get('filter_result') else "PASS"
            })
    
    return {
        "candidates": candidates,
        "disclaimer": DISCLAIMER,
        "total": len(candidates)
    }


@app.get("/candidates/filtered-out")
async def get_filtered_candidates():
    """
    Get all filtered out candidates (FAIL filter status).
    
    Returns candidates that failed hard filters.
    """
    from .storage import filtered_candidates_store
    
    if not filtered_candidates_store:
        return {
            "candidates": [],
            "disclaimer": DISCLAIMER,
            "total": 0
        }
    
    candidates = [
        {
            "id": c['profile'].id,
            "name": c['profile'].name,
            "filter_status": c['filter_result'].status,
            "filter_reasons": c['filter_result'].filter_reasons,
            "reason": c.get('reason', 'Failed hard filters'),
            "years_of_experience": c['profile'].years_of_experience,
            "primary_skills": c['profile'].primary_skills[:5]
        }
        for c in filtered_candidates_store
    ]
    
    return {
        "candidates": candidates,
        "disclaimer": DISCLAIMER,
        "total": len(candidates)
    }


@app.get("/candidates/{candidate_id}", response_model=dict)
async def get_candidate(candidate_id: str):
    """
    Get detailed information about a specific candidate.
    
    Includes:
    - Full profile
    - Score breakdown with adaptability rubric
    - Adaptability explanation
    - Suggested interview questions
    - Filter result
    - Disclaimer
    
    ⚠️ DISCLAIMER: This is a decision-support tool only.
    """
    from .storage import candidates_store as store
    
    candidate = None
    for c in store:
        if isinstance(c, dict) and 'profile' in c and c['profile'].id == candidate_id:
            candidate = c
            break
    
    # Also check filtered out candidates
    if not candidate:
        from .storage import filtered_candidates_store
        for c in filtered_candidates_store:
            if c['profile'].id == candidate_id:
                candidate = c
                break
    
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    result = {
        "profile": candidate['profile'].model_dump(),
        "rank": candidate.get('rank', 0),
        "fit_category": candidate.get('fit_category', 'N/A'),
        "reason": candidate.get('reason', ''),
        "adaptability_reason": candidate.get('adaptability_reason', ''),
        "suggested_questions": candidate.get('suggested_questions', []),
        "resume_summary": candidate['profile'].raw_text[:500] + "..." if len(candidate['profile'].raw_text) > 500 else candidate['profile'].raw_text,
        "recommended_track": candidate.get('recommended_track', 'Guidewire BA'),
        "disclaimer": DISCLAIMER
    }
    
    # Add score breakdown if available (ranked candidates)
    if 'score_breakdown' in candidate:
        result["score_breakdown"] = candidate['score_breakdown'].model_dump()
    
    # Add filter result if available
    if 'filter_result' in candidate and candidate['filter_result']:
        result["filter_result"] = candidate['filter_result'].model_dump()
    
    return result


@app.get("/requirements")
async def get_requirements():
    """Get current job requirements."""
    return job_requirements.model_dump()


@app.post("/requirements")
async def update_requirements(requirements: JobRequirements):
    """Update job requirements and re-rank candidates."""
    global job_requirements
    
    job_requirements = requirements
    
    # Re-rank existing candidates if any
    from .storage import candidates_store as store, filtered_candidates_store as filtered_store
    if store:
        profiles = [c['profile'] for c in store if isinstance(c, dict) and 'profile' in c]
        
        # Apply hard filters
        filter_results = {}
        if job_requirements.hard_filters:
            for profile in profiles:
                filter_result = apply_hard_filters(profile, job_requirements.hard_filters)
                filter_results[profile.id] = filter_result
        
        # Re-rank with filters
        ranked, filtered_out = rank_candidates(profiles, job_requirements, filter_results)
        store.clear()
        store.extend(ranked)
        filtered_store.clear()
        filtered_store.extend(filtered_out)
    
    return {"message": "Requirements updated", "requirements": job_requirements.model_dump()}


# ==================== INTERVIEW SESSION APIs ====================
# Import interview functions here to avoid circular import
from .interview_api import (
    create_interview_session,
    start_interview,
    submit_answer,
    ask_question,
    end_interview,
    get_interview_session,
    get_candidate_interviews,
    CreateInterviewRequest,
    SubmitAnswerRequest,
    UpdateSessionRequest
)


@app.post("/interviews")
async def create_interview(request: CreateInterviewRequest):
    """Create a new interview session for a candidate."""
    session = create_interview_session(request.candidate_id, request.interviewer_name)
    return session.model_dump()


@app.get("/interviews/{session_id}")
async def get_interview(session_id: str):
    """Get interview session details."""
    session = get_interview_session(session_id)
    return session.model_dump()


@app.post("/interviews/{session_id}/start")
async def start_interview_session(session_id: str):
    """Start an interview session."""
    session = start_interview(session_id)
    return session.model_dump()


@app.post("/interviews/{session_id}/ask")
async def ask_interview_question(session_id: str, question: str):
    """Ask a question during the interview."""
    session = ask_question(session_id, question)
    return session.model_dump()


@app.post("/interviews/{session_id}/answer")
async def submit_candidate_answer(session_id: str, request: SubmitAnswerRequest):
    """
    Submit a candidate answer and get real-time evaluation.
    
    This is the core real-time evaluation endpoint that:
    - Evaluates the answer
    - Scores competencies
    - Surfaces insights from resume
    - Generates follow-up questions
    """
    evaluation = submit_answer(session_id, request.answer_text, request.question)
    return evaluation.model_dump()


@app.post("/interviews/{session_id}/end")
async def end_interview_session(session_id: str):
    """End an interview session."""
    session = end_interview(session_id)
    return session.model_dump()


@app.get("/interviews/candidate/{candidate_id}")
async def get_candidate_interviews_list(candidate_id: str):
    """Get all interview sessions for a candidate."""
    sessions = get_candidate_interviews(candidate_id)
    return [s.model_dump() for s in sessions]


# ==================== SCHEDULING APIs ====================
from .schedule_api import (
    schedule_interview,
    get_scheduled_interviews,
    get_scheduled_interview,
    update_scheduled_interview_status,
    cancel_scheduled_interview,
    generate_email_invite,
    ScheduleInterviewRequest,
    ScheduleInterviewResponse
)


@app.post("/schedule", response_model=ScheduleInterviewResponse)
async def schedule_interview_endpoint(request: ScheduleInterviewRequest):
    """
    Schedule an interview and send email invite.
    
    This endpoint:
    1. Creates a scheduled interview
    2. Sends email invite to candidate (if email provided)
    3. Returns confirmation with email status
    
    Email Configuration:
    - Set EMAIL_MOCK_MODE=false to send real emails
    - Configure SMTP settings via environment variables:
      * SMTP_SERVER (default: smtp.gmail.com)
      * SMTP_PORT (default: 587)
      * SMTP_USERNAME
      * SMTP_PASSWORD
      * SENDER_EMAIL (default: recruitment@company.com)
      * SENDER_NAME (default: Recruitment Team)
    """
    scheduled, email_sent, email_message = schedule_interview(
        candidate_id=request.candidate_id,
        interviewer_name=request.interviewer_name,
        interview_date=request.interview_date,
        interview_time=request.interview_time,
        interview_type=request.interview_type,
        notes=request.notes,
        candidate_email=getattr(request, 'candidate_email', None),
        cc_emails=getattr(request, 'cc_emails', None)
    )
    
    # Generate email preview
    email_content = generate_email_invite(scheduled, getattr(request, 'candidate_email', None))
    
    return ScheduleInterviewResponse(
        scheduled_interview=scheduled,
        email_sent=email_sent,
        email_preview=email_content
    )


@app.get("/schedule")
async def get_all_scheduled_interviews(candidate_id: Optional[str] = None):
    """Get all scheduled interviews, optionally filtered by candidate_id."""
    scheduled = get_scheduled_interviews(candidate_id)
    return [s.model_dump() for s in scheduled]


@app.get("/schedule/{schedule_id}")
async def get_scheduled_interview_endpoint(schedule_id: str):
    """Get a specific scheduled interview by ID."""
    scheduled = get_scheduled_interview(schedule_id)
    return scheduled.model_dump()


@app.post("/schedule/{schedule_id}/cancel")
async def cancel_scheduled_interview_endpoint(schedule_id: str):
    """Cancel a scheduled interview."""
    scheduled = cancel_scheduled_interview(schedule_id)
    return scheduled.model_dump()


@app.get("/schedule/candidate/{candidate_id}")
async def get_candidate_scheduled_interviews(candidate_id: str):
    """Get all scheduled interviews for a specific candidate."""
    scheduled = get_scheduled_interviews(candidate_id)
    return [s.model_dump() for s in scheduled]


# ==================== INTERVIEW EVALUATION API ====================

class InterviewEvaluationRequest(BaseModel):
    """Request for interview evaluation based on interviewer notes."""
    interviewer_notes: str
    interview_transcript: Optional[str] = None
    overall_impression: str = "neutral"  # positive, neutral, negative


@app.post("/candidates/{candidate_id}/interview-eval")
async def evaluate_interview(candidate_id: str, request: InterviewEvaluationRequest):
    """
    Evaluate candidate based on interviewer notes and transcript.
    Works without OpenAI (uses rule-based fallback).
    
    Returns:
    - Strengths
    - Gaps
    - Evidence
    - Competency scores
    - Follow-up questions
    - Recommendation
    
    ⚠️ DISCLAIMER: This is a decision-support tool only.
    """
    from .storage import candidates_store as store
    
    # Find candidate
    candidate = None
    for c in store:
        if isinstance(c, dict) and 'profile' in c and c['profile'].id == candidate_id:
            candidate = c
            break
    
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    # Simple rule-based evaluation (works without OpenAI)
    notes_lower = request.interviewer_notes.lower()
    transcript_lower = request.interview_transcript.lower() if request.interview_transcript else ""
    combined_text = notes_lower + " " + transcript_lower
    
    # Extract strengths
    strengths = []
    strength_keywords = {
        "strong": ["strong", "excellent", "good", "impressive", "solid"],
        "technical": ["technical", "technical skills", "coding", "implementation"],
        "communication": ["communication", "articulate", "clear", "explained well"],
        "experience": ["experience", "experienced", "knowledge", "familiar"]
    }
    
    for category, keywords in strength_keywords.items():
        if any(keyword in combined_text for keyword in keywords):
            strengths.append(f"Strong {category} demonstrated")
    
    # Extract gaps
    gaps = []
    gap_keywords = {
        "experience": ["lacks", "missing", "no experience", "limited"],
        "technical": ["weak", "struggled", "difficulty", "not familiar"],
        "communication": ["unclear", "confused", "didn't explain"]
    }
    
    for category, keywords in gap_keywords.items():
        if any(keyword in combined_text for keyword in keywords):
            gaps.append(f"Potential gap in {category}")
    
    # Generate competency scores (simple rule-based)
    competency_scores = {}
    for competency in ["Requirements Analysis", "Stakeholder Management", "Guidewire Configuration", 
                       "Integration Design", "Business Process Mapping", "Testing & QA", 
                       "Documentation", "Problem Solving"]:
        score = 50  # Default neutral
        if any(keyword in combined_text for keyword in competency.lower().split()):
            score = 70
        if request.overall_impression == "positive":
            score += 15
        elif request.overall_impression == "negative":
            score -= 20
        competency_scores[competency] = max(0, min(100, score))
    
    # Generate follow-up questions
    follow_ups = []
    if "guidewire" in combined_text:
        follow_ups.append("Can you provide more details about your Guidewire implementation experience?")
    if "integration" in combined_text:
        follow_ups.append("What challenges did you face in integration projects?")
    if not strengths:
        follow_ups.append("What specific examples can you share from your past projects?")
    
    # Recommendation
    if request.overall_impression == "positive" and len(strengths) > len(gaps):
        recommendation = "proceed"
    elif request.overall_impression == "negative" or len(gaps) > len(strengths):
        recommendation = "review"
    else:
        recommendation = "review"
    
    return {
        "strengths": strengths if strengths else ["No specific strengths identified"],
        "gaps": gaps if gaps else ["No specific gaps identified"],
        "evidence": request.interviewer_notes[:200] + "..." if len(request.interviewer_notes) > 200 else request.interviewer_notes,
        "competency_scores": competency_scores,
        "follow_up_questions": follow_ups[:3],
        "recommendation": recommendation,
        "disclaimer": DISCLAIMER
    }

