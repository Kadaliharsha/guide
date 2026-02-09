"""
Shared in-memory storage for candidates and interview sessions.
This module exists to avoid circular imports.
"""
from typing import List, Dict
from .models import InterviewSession, ScheduledInterview

# In-memory storage for processed candidates (ranked - PASS)
candidates_store: List[dict] = []

# In-memory storage for filtered out candidates (FAIL)
filtered_candidates_store: List[dict] = []

# In-memory storage for interview sessions
interview_sessions: Dict[str, InterviewSession] = {}

# In-memory storage for scheduled interviews
scheduled_interviews: List[ScheduledInterview] = []

