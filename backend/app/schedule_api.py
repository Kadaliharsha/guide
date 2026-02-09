"""
Interview scheduling and email invite functionality.
"""
import uuid
from datetime import datetime
from typing import List, Optional
from fastapi import HTTPException
from pydantic import BaseModel

from .models import ScheduledInterview
from .storage import scheduled_interviews, candidates_store
from .email_service import send_interview_invite, get_email_config


class ScheduleInterviewRequest(BaseModel):
    """Request to schedule an interview."""
    candidate_id: str
    interviewer_name: str
    interview_date: str  # YYYY-MM-DD
    interview_time: str   # HH:MM
    interview_type: str = "Technical"
    notes: str = ""
    candidate_email: Optional[str] = None  # Candidate email address
    cc_emails: Optional[List[str]] = None  # CC emails (e.g., recruiter, hiring manager)


class ScheduleInterviewResponse(BaseModel):
    """Response after scheduling interview."""
    scheduled_interview: ScheduledInterview
    email_sent: bool
    email_preview: str


def get_candidate_name(candidate_id: str) -> Optional[str]:
    """Get candidate name from candidates_store."""
    for candidate in candidates_store:
        if isinstance(candidate, dict) and candidate.get('profile', {}).id == candidate_id:
            return candidate['profile'].name
    return None


def get_candidate_email(candidate_id: str) -> Optional[str]:
    """Get candidate email from candidates_store."""
    for candidate in candidates_store:
        if isinstance(candidate, dict) and candidate.get('profile', {}).id == candidate_id:
            return getattr(candidate['profile'], 'email', None)
    return None


def generate_email_invite(scheduled: ScheduledInterview, candidate_email: str = None) -> str:
    """
    Generate email invite content preview.
    Returns a text preview of the email that will be sent.
    """
    from .email_service import generate_interview_invite_html
    
    _, text_body = generate_interview_invite_html(scheduled, candidate_email)
    return text_body


def schedule_interview(
    candidate_id: str,
    interviewer_name: str,
    interview_date: str,
    interview_time: str,
    interview_type: str = "Technical",
    notes: str = "",
    candidate_email: Optional[str] = None,
    cc_emails: Optional[List[str]] = None
) -> tuple[ScheduledInterview, bool, str]:
    """
    Schedule an interview for a candidate.
    
    Args:
        candidate_id: ID of the candidate
        interviewer_name: Name of the interviewer
        interview_date: Date in YYYY-MM-DD format
        interview_time: Time in HH:MM format
        interview_type: Type of interview (Technical, HR, etc.)
        notes: Additional notes
        
    Returns:
        ScheduledInterview object
    """
    # Verify candidate exists
    candidate_name = get_candidate_name(candidate_id)
    if not candidate_name:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    # Create scheduled interview
    schedule_id = str(uuid.uuid4())[:12]
    scheduled = ScheduledInterview(
        id=schedule_id,
        candidate_id=candidate_id,
        candidate_name=candidate_name,
        interviewer_name=interviewer_name,
        interview_date=interview_date,
        interview_time=interview_time,
        interview_type=interview_type,
        status="scheduled",
        notes=notes,
        email_sent=False,  # Will be updated after email is sent
        created_at=datetime.now().isoformat()
    )
    
    # Send email invite if candidate email is provided
    email_sent = False
    email_message = "No email address provided"
    
    # If email not provided, try to get from candidate profile
    if not candidate_email:
        candidate_email = get_candidate_email(candidate_id)
    
    if candidate_email:
        try:
            email_sent, email_message = send_interview_invite(
                scheduled_interview=scheduled,
                candidate_email=candidate_email,
                cc_emails=cc_emails
            )
            scheduled.email_sent = email_sent
        except Exception as e:
            email_message = f"Error sending email: {str(e)}"
            print(f"WARNING: {email_message}")
    else:
        email_message = "Candidate email not found. Please provide email address when scheduling."
    
    # Store scheduled interview
    scheduled_interviews.append(scheduled)
    
    return scheduled, email_sent, email_message


def get_scheduled_interviews(candidate_id: Optional[str] = None) -> List[ScheduledInterview]:
    """
    Get scheduled interviews, optionally filtered by candidate_id.
    
    Args:
        candidate_id: Optional candidate ID to filter by
        
    Returns:
        List of scheduled interviews
    """
    if candidate_id:
        return [s for s in scheduled_interviews if s.candidate_id == candidate_id]
    return scheduled_interviews.copy()


def get_scheduled_interview(schedule_id: str) -> ScheduledInterview:
    """Get a specific scheduled interview by ID."""
    for scheduled in scheduled_interviews:
        if scheduled.id == schedule_id:
            return scheduled
    raise HTTPException(status_code=404, detail="Scheduled interview not found")


def update_scheduled_interview_status(schedule_id: str, status: str) -> ScheduledInterview:
    """Update the status of a scheduled interview."""
    scheduled = get_scheduled_interview(schedule_id)
    scheduled.status = status
    return scheduled


def cancel_scheduled_interview(schedule_id: str) -> ScheduledInterview:
    """Cancel a scheduled interview."""
    return update_scheduled_interview_status(schedule_id, "cancelled")

