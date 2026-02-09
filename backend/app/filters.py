"""
ATS-style hard filters for candidate screening.
Filters candidates before ranking based on strict criteria.
"""
import re
from typing import List, Tuple
from .models import CandidateProfile, HardFilters, FilterResult


def check_guidewire_required(profile: CandidateProfile, filters: HardFilters) -> Tuple[bool, str]:
    """
    Check if candidate has Guidewire experience when required.
    
    Returns:
        (has_guidewire, reason)
    """
    if not filters.guidewire_required:
        return True, "Guidewire not required"
    
    # Check for Guidewire-related terms
    guidewire_terms = ["guidewire", "claimscenter", "policycenter", "billingcenter"]
    resume_lower = profile.raw_text.lower()
    skills_lower = [s.lower() for s in profile.primary_skills + profile.domain_experience]
    
    has_guidewire = False
    evidence = []
    
    # Check in skills
    for skill in skills_lower:
        if any(term in skill for term in guidewire_terms):
            has_guidewire = True
            evidence.append(skill)
            break
    
    # Check in resume text
    if not has_guidewire:
        for term in guidewire_terms:
            if term in resume_lower:
                has_guidewire = True
                evidence.append(f"Found '{term}' in resume")
                break
    
    if has_guidewire:
        return True, f"Guidewire experience found: {', '.join(evidence[:2])}"
    else:
        return False, "No Guidewire experience found in resume"


def check_experience_range(profile: CandidateProfile, filters: HardFilters) -> Tuple[bool, str]:
    """
    Check if candidate's experience is within required range.
    
    Returns:
        (passes, reason)
    """
    years = profile.years_of_experience
    
    # Check minimum
    if filters.min_experience is not None:
        if years < filters.min_experience:
            return False, f"Experience {years:.1f} years is below minimum {filters.min_experience} years"
    
    # Check maximum
    if filters.max_experience is not None:
        if years > filters.max_experience:
            return False, f"Experience {years:.1f} years exceeds maximum {filters.max_experience} years"
    
    if filters.min_experience or filters.max_experience:
        return True, f"Experience {years:.1f} years within required range"
    
    return True, "No experience range specified"


def check_location(profile: CandidateProfile, filters: HardFilters) -> Tuple[bool, str, str]:
    """
    Check if candidate's location matches requirement.
    
    Returns:
        (passes, status, reason) where status is PASS/FAIL/UNKNOWN
    """
    if not filters.location_required:
        return True, "PASS", "Location not required"
    
    resume_lower = profile.raw_text.lower()
    location_lower = filters.location_required.lower()
    
    # Use extracted location if available
    if profile.location:
        profile_location_lower = profile.location.lower()
        if location_lower in profile_location_lower or profile_location_lower in location_lower:
            return True, "PASS", f"Location match found: {profile.location}"
    
    # Simple keyword matching (prototype approach)
    location_keywords = {
        "remote": ["remote", "work from home", "wfh", "distributed"],
        "bangalore": ["bangalore", "bengaluru", "bangalore,", "bengaluru,"],
        "hyderabad": ["hyderabad", "hyderabad,"],
        "pune": ["pune", "pune,"],
        "mumbai": ["mumbai", "mumbai,"],
        "delhi": ["delhi", "ncr", "gurgaon", "noida"]
    }
    
    # Check if location keyword appears in resume
    location_found = False
    for keyword, variants in location_keywords.items():
        if keyword in location_lower:
            for variant in variants:
                if variant in resume_lower:
                    location_found = True
                    return True, "PASS", f"Location match found: {keyword}"
    
    # Check for explicit location mention
    if location_lower in resume_lower:
        return True, "PASS", f"Location '{filters.location_required}' found in resume"
    
    # If location required but not found, return UNKNOWN (not FAIL)
    # Because location might not be explicitly mentioned in resume
    return False, "UNKNOWN", f"Location '{filters.location_required}' not found in resume (may be missing)"


def check_notice_period(profile: CandidateProfile, filters: HardFilters) -> Tuple[bool, str, str]:
    """
    Check if candidate's notice period is within limit.
    
    Returns:
        (passes, status, reason) where status is PASS/FAIL/UNKNOWN
    """
    if not filters.max_notice_period_days:
        return True, "PASS", "Notice period not specified"
    
    resume_lower = profile.raw_text.lower()
    
    # Patterns to find notice period
    notice_patterns = [
        r'(\d+)\s*(?:days?|day)\s*(?:notice|notice period)',
        r'notice\s*(?:period)?\s*:?\s*(\d+)\s*(?:days?|day)',
        r'(\d+)\s*(?:days?|day)\s*(?:notice)',
        r'available\s*(?:in|after)\s*(\d+)\s*(?:days?|day)',
    ]
    
    notice_days = None
    for pattern in notice_patterns:
        match = re.search(pattern, resume_lower)
        if match:
            notice_days = int(match.group(1))
            break
    
    if notice_days is None:
        # Notice period not mentioned - return UNKNOWN
        return True, "UNKNOWN", "Notice period not mentioned in resume"
    
    if notice_days > filters.max_notice_period_days:
        return False, "FAIL", f"Notice period {notice_days} days exceeds maximum {filters.max_notice_period_days} days"
    
    return True, "PASS", f"Notice period {notice_days} days is within limit"


def apply_hard_filters(profile: CandidateProfile, filters: HardFilters) -> FilterResult:
    """
    Apply all hard filters to a candidate profile.
    
    Returns:
        FilterResult with status (PASS/FAIL/UNKNOWN) and reasons
    """
    if not filters:
        # Even without filters, check for 0 years experience (likely parsing error)
        # Treat 0 years as FAIL to exclude from ranking
        if profile.years_of_experience == 0.0:
            return FilterResult(
                status="FAIL",
                filter_reasons=["Experience could not be determined (0 years) - likely parsing error, needs manual review"],
                guidewire_track="Guidewire BA"
            )
        return FilterResult(
            status="PASS",
            filter_reasons=["No hard filters specified"],
            guidewire_track="Guidewire BA"
        )
    
    reasons = []
    fails = []
    unknowns = []
    
    # Check for 0 years experience (likely parsing error) - treat as FAIL
    if profile.years_of_experience == 0.0:
        fails.append("Experience could not be determined (0 years) - likely parsing error, needs manual review")
    
    # Check Guidewire requirement
    if filters.guidewire_required:
        has_guidewire, reason = check_guidewire_required(profile, filters)
        if not has_guidewire:
            fails.append(reason)
        else:
            reasons.append(reason)
    
    # Check experience range
    exp_passes, exp_reason = check_experience_range(profile, filters)
    if not exp_passes:
        fails.append(exp_reason)
    else:
        reasons.append(exp_reason)
    
    # Check location
    loc_passes, loc_status, loc_reason = check_location(profile, filters)
    if loc_status == "FAIL":
        fails.append(loc_reason)
    elif loc_status == "UNKNOWN":
        unknowns.append(loc_reason)
    else:
        reasons.append(loc_reason)
    
    # Check notice period
    notice_passes, notice_status, notice_reason = check_notice_period(profile, filters)
    if notice_status == "FAIL":
        fails.append(notice_reason)
    elif notice_status == "UNKNOWN":
        unknowns.append(notice_reason)
    else:
        reasons.append(notice_reason)
    
    # Determine final status
    if fails:
        status = "FAIL"
        filter_reasons = fails + unknowns
    elif unknowns and not reasons:
        status = "UNKNOWN"
        filter_reasons = unknowns
    else:
        status = "PASS"
        filter_reasons = reasons + unknowns
    
    # Determine track (Guidewire BA or Non-Guidewire BA)
    has_guidewire, _ = check_guidewire_required(profile, filters)
    guidewire_track = "Guidewire BA" if has_guidewire else "Non-Guidewire BA"
    
    return FilterResult(
        status=status,
        filter_reasons=filter_reasons,
        guidewire_track=guidewire_track
    )

