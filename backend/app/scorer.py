"""
Explainable scoring system for ranking candidates.
Uses weighted combination of Direct Match, Adjacent Match, and Adaptability scores.
"""
from typing import List
from .models import (
    CandidateProfile, 
    ScoreBreakdown, 
    JobRequirements,
    AdaptabilityBreakdown
)


# Default job requirements (can be customized via API)
DEFAULT_REQUIREMENTS = JobRequirements(
    required_skills=["Guidewire", "Java"],
    preferred_skills=["PolicyCenter", "Integration", "API"],
    domain_requirements=["Guidewire PolicyCenter"],
    min_experience=3.0
)


def calculate_direct_match_score(profile: CandidateProfile, requirements: JobRequirements) -> tuple[float, str]:
    """
    Calculate score for exact skill matches.
    
    Args:
        profile: Candidate profile
        requirements: Job requirements
        
    Returns:
        Tuple of (score 0-100, explanation)
    """
    required_matches = 0
    preferred_matches = 0
    
    profile_skills_lower = [s.lower() for s in profile.primary_skills]
    
    # Check required skills
    for req_skill in requirements.required_skills:
        if any(req_skill.lower() in skill for skill in profile_skills_lower):
            required_matches += 1
    
    # Check preferred skills
    for pref_skill in requirements.preferred_skills:
        if any(pref_skill.lower() in skill for skill in profile_skills_lower):
            preferred_matches += 1
    
    # Weight: required skills 70%, preferred skills 30%
    required_weight = 0.7
    preferred_weight = 0.3
    
    if len(requirements.required_skills) == 0:
        required_score = 0
    else:
        required_score = (required_matches / len(requirements.required_skills)) * 100
    
    if len(requirements.preferred_skills) == 0:
        preferred_score = 0
    else:
        preferred_score = (preferred_matches / len(requirements.preferred_skills)) * 100
    
    direct_score = (required_score * required_weight) + (preferred_score * preferred_weight)
    
    explanation = f"Direct matches: {required_matches}/{len(requirements.required_skills)} required, {preferred_matches}/{len(requirements.preferred_skills)} preferred"
    
    return min(100, direct_score), explanation


def calculate_adjacent_match_score(profile: CandidateProfile, requirements: JobRequirements) -> tuple[float, str]:
    """
    Calculate score for transferable/adjacent skills (Toyota analogy).
    Example: ClaimsCenter experience can adapt to PolicyCenter.
    
    Args:
        profile: Candidate profile
        requirements: Job requirements
        
    Returns:
        Tuple of (score 0-100, explanation)
    """
    # Skill ecosystem mappings (transferable skills)
    skill_ecosystems = {
        "guidewire": ["claimscenter", "policycenter", "billingcenter"],
        "claimscenter": ["policycenter", "billingcenter", "guidewire integration"],
        "policycenter": ["claimscenter", "billingcenter", "guidewire integration"],
        "billingcenter": ["claimscenter", "policycenter", "guidewire integration"],
        "java": ["spring", "j2ee", "enterprise java"],
        "python": ["django", "flask", "fastapi"],
        "javascript": ["react", "angular", "vue", "node.js"],
        "integration": ["api", "rest", "soap", "microservices"],
    }
    
    adjacent_matches = 0
    total_requirements = len(requirements.required_skills) + len(requirements.preferred_skills)
    
    if total_requirements == 0:
        return 0, "No requirements to match"
    
    all_requirements = [r.lower() for r in requirements.required_skills + requirements.preferred_skills]
    all_profile_skills = [s.lower() for s in profile.primary_skills + profile.adjacent_skills]
    
    for req in all_requirements:
        # Check direct match first
        if any(req in skill for skill in all_profile_skills):
            adjacent_matches += 1
            continue
        
        # Check ecosystem matches
        for ecosystem_key, related_skills in skill_ecosystems.items():
            if ecosystem_key in req:
                # Check if candidate has any related skill
                for related in related_skills:
                    if any(related in skill for skill in all_profile_skills):
                        adjacent_matches += 0.8  # Partial credit for ecosystem match
                        break
                break
    
    score = (adjacent_matches / total_requirements) * 100
    
    explanation = f"Adjacent/transferable skills found: {adjacent_matches:.1f} matches out of {total_requirements} requirements"
    
    return min(100, score), explanation


def calculate_adaptability_score(profile: CandidateProfile, requirements: JobRequirements) -> tuple[float, str, AdaptabilityBreakdown]:
    """
    Calculate adaptability score with detailed rubric breakdown.
    Uses explicit rubric: Breadth (25), Cross-Module (30), Delivery (25), Integration (20).
    
    Args:
        profile: Candidate profile
        requirements: Job requirements
        
    Returns:
        Tuple of (score 0-100, explanation, breakdown)
    """
    breakdown = AdaptabilityBreakdown()
    total_score = 0
    
    # 1. Breadth of Skills (0-25 points)
    unique_skills = len(set(profile.primary_skills + profile.adjacent_skills))
    if unique_skills >= 5:
        breadth_score = 25
        breadth_reason = f"{unique_skills} unique skills (excellent breadth)"
    elif unique_skills >= 3:
        breadth_score = 15
        breadth_reason = f"{unique_skills} unique skills (good breadth)"
    else:
        breadth_score = 5
        breadth_reason = f"{unique_skills} unique skills (limited breadth)"
    
    breakdown.breadth_of_skills = {
        "score": breadth_score,
        "max": 25,
        "reason": breadth_reason
    }
    total_score += breadth_score
    
    # 2. Cross-Module Experience (0-30 points)
    guidewire_modules = ["claimscenter", "policycenter", "billingcenter"]
    resume_lower = profile.raw_text.lower()
    skills_lower = [s.lower() for s in profile.primary_skills + profile.domain_experience]
    
    module_count = 0
    for module in guidewire_modules:
        if any(module in skill for skill in skills_lower) or module in resume_lower:
            module_count += 1
    
    if module_count >= 2:
        cross_module_score = 30
        cross_module_reason = f"Multiple Guidewire modules ({module_count}) - excellent cross-module experience"
    elif module_count == 1:
        # Check if integration experience exists
        has_integration = any("integration" in skill.lower() or "api" in skill.lower() 
                             for skill in skills_lower)
        if has_integration:
            cross_module_score = 20
            cross_module_reason = f"Single module + integration experience"
        else:
            cross_module_score = 10
            cross_module_reason = f"Single Guidewire module only"
    else:
        cross_module_score = 0
        cross_module_reason = "No Guidewire module experience"
    
    breakdown.cross_module_experience = {
        "score": cross_module_score,
        "max": 30,
        "reason": cross_module_reason
    }
    total_score += cross_module_score
    
    # 3. Delivery Experience (0-25 points)
    delivery_keywords = ["implementation", "delivery", "project", "end-to-end", "deployment"]
    delivery_mentions = sum(1 for keyword in delivery_keywords if keyword in resume_lower)
    
    if delivery_mentions >= 3:
        delivery_score = 25
        delivery_reason = "Strong delivery experience (end-to-end projects)"
    elif delivery_mentions >= 2:
        delivery_score = 15
        delivery_reason = "Good delivery experience (multiple projects)"
    elif delivery_mentions >= 1:
        delivery_score = 5
        delivery_reason = "Limited delivery experience"
    else:
        delivery_score = 0
        delivery_reason = "No clear delivery experience mentioned"
    
    breakdown.delivery_experience = {
        "score": delivery_score,
        "max": 25,
        "reason": delivery_reason
    }
    total_score += delivery_score
    
    # 4. Integration Experience (0-20 points)
    integration_keywords = ["integration", "api", "web service", "rest", "soap", "interface"]
    integration_mentions = sum(1 for keyword in integration_keywords 
                              if keyword in resume_lower or 
                              any(keyword in skill.lower() for skill in skills_lower))
    
    if integration_mentions >= 2:
        integration_score = 20
        integration_reason = "Strong integration experience (API/web services)"
    elif integration_mentions >= 1:
        integration_score = 10
        integration_reason = "Some integration experience"
    else:
        integration_score = 0
        integration_reason = "No integration experience mentioned"
    
    breakdown.integration_experience = {
        "score": integration_score,
        "max": 20,
        "reason": integration_reason
    }
    total_score += integration_score
    
    # Generate explanation
    explanation = f"Adaptability breakdown: Breadth ({breadth_score}/25), Cross-Module ({cross_module_score}/30), Delivery ({delivery_score}/25), Integration ({integration_score}/20)"
    
    return min(100, total_score), explanation, breakdown


def score_candidate(profile: CandidateProfile, requirements: JobRequirements = None, is_guidewire_track: bool = True) -> ScoreBreakdown:
    """
    Calculate complete score breakdown for a candidate.
    Supports both Guidewire BA and Non-Guidewire BA tracks.
    
    Args:
        profile: Candidate profile
        requirements: Job requirements (uses default if not provided)
        is_guidewire_track: Whether to use Guidewire-specific scoring
        
    Returns:
        ScoreBreakdown with all components
    """
    if requirements is None:
        requirements = DEFAULT_REQUIREMENTS
    
    # Check if Guidewire track or Non-Guidewire fallback
    if not is_guidewire_track:
        return score_non_guidewire_ba(profile, requirements)
    
    # Calculate individual scores
    direct_score, direct_expl = calculate_direct_match_score(profile, requirements)
    adjacent_score, adjacent_expl = calculate_adjacent_match_score(profile, requirements)
    adaptability_score, adaptability_expl, adaptability_breakdown = calculate_adaptability_score(profile, requirements)
    
    # Weighted combination: 40% direct, 35% adjacent, 25% adaptability
    weights = {
        'direct': 0.40,
        'adjacent': 0.35,
        'adaptability': 0.25
    }
    
    final_score = (
        direct_score * weights['direct'] +
        adjacent_score * weights['adjacent'] +
        adaptability_score * weights['adaptability']
    )
    
    return ScoreBreakdown(
        direct_match_score=round(direct_score, 2),
        adjacent_match_score=round(adjacent_score, 2),
        adaptability_score=round(adaptability_score, 2),
        final_score=round(final_score, 2),
        direct_match_explanation=direct_expl,
        adjacent_match_explanation=adjacent_expl,
        adaptability_explanation=adaptability_expl,
        adaptability_breakdown=adaptability_breakdown
    )


def score_non_guidewire_ba(profile: CandidateProfile, requirements: JobRequirements) -> ScoreBreakdown:
    """
    Score candidate for Non-Guidewire BA track.
    Focuses on BA fundamentals, adjacent domains, and technical skills.
    
    Args:
        profile: Candidate profile
        requirements: Job requirements
        
    Returns:
        ScoreBreakdown for Non-Guidewire BA track
    """
    # BA Fundamentals Score (40% weight)
    ba_keywords = ["requirements", "stakeholder", "business analysis", "ba", "documentation", "process"]
    resume_lower = profile.raw_text.lower()
    ba_mentions = sum(1 for keyword in ba_keywords if keyword in resume_lower)
    ba_score = min(100, (ba_mentions / len(ba_keywords)) * 100)
    ba_expl = f"BA fundamentals: {ba_mentions} key terms found"
    
    # Adjacent Domains Score (30% weight)
    adjacent_domains = ["insurance", "p&c", "property", "casualty", "enterprise", "erp", "crm"]
    domain_mentions = sum(1 for domain in adjacent_domains if domain in resume_lower)
    domain_score = min(100, (domain_mentions / len(adjacent_domains)) * 100)
    domain_expl = f"Adjacent domain experience: {domain_mentions} domains found"
    
    # Technical Skills Score (20% weight)
    tech_keywords = ["java", "sql", "api", "integration", "database", "xml", "json"]
    tech_mentions = sum(1 for keyword in tech_keywords if keyword in resume_lower)
    tech_score = min(100, (tech_mentions / len(tech_keywords)) * 100)
    tech_expl = f"Technical skills: {tech_mentions} technologies found"
    
    # Adaptability Score (10% weight)
    adaptability_score, adaptability_expl, adaptability_breakdown = calculate_adaptability_score(profile, requirements)
    
    # Weighted combination for Non-Guidewire BA
    final_score = (
        ba_score * 0.40 +
        domain_score * 0.30 +
        tech_score * 0.20 +
        adaptability_score * 0.10
    )
    
    return ScoreBreakdown(
        direct_match_score=round(ba_score, 2),
        adjacent_match_score=round(domain_score, 2),
        adaptability_score=round(adaptability_score, 2),
        final_score=round(final_score, 2),
        direct_match_explanation=ba_expl,
        adjacent_match_explanation=domain_expl,
        adaptability_explanation=adaptability_expl,
        adaptability_breakdown=adaptability_breakdown
    )


def rank_candidates(profiles: List[CandidateProfile], requirements: JobRequirements = None, filter_results: dict = None) -> tuple[List[dict], List[dict]]:
    """
    Rank candidates by final score with hard filter support.
    Returns both ranked (PASS) and filtered out (FAIL) candidates.
    
    Args:
        profiles: List of candidate profiles
        requirements: Job requirements
        filter_results: Dict mapping candidate_id to FilterResult
        
    Returns:
        Tuple of (ranked_candidates, filtered_out_candidates)
    """
    if requirements is None:
        requirements = DEFAULT_REQUIREMENTS
    
    if filter_results is None:
        filter_results = {}
    
    ranked = []
    filtered_out = []
    
    for profile in profiles:
        filter_result = filter_results.get(profile.id)
        
        # Skip FAIL candidates (they go to filtered_out)
        if filter_result and filter_result.status == "FAIL":
            filtered_out.append({
                'profile': profile,
                'filter_result': filter_result,
                'reason': '; '.join(filter_result.filter_reasons)
            })
            continue
        
        # Exclude candidates with 0 years experience from ranking (likely parsing error)
        # They should be in the "Filtered Out" tab for manual review
        if profile.years_of_experience == 0.0:
            # Create or update filter_result to mark as FAIL
            if not filter_result:
                from .models import FilterResult
                filter_result = FilterResult(
                    status="FAIL",
                    filter_reasons=["Experience could not be determined (0 years) - likely parsing error, needs manual review"],
                    guidewire_track="Guidewire BA"
                )
            elif filter_result.status != "FAIL":
                # Update to FAIL if it wasn't already FAIL
                filter_result.status = "FAIL"
                filter_result.filter_reasons.append("Experience could not be determined (0 years) - likely parsing error, needs manual review")
            
            # Move to filtered_out and skip ranking
            filtered_out.append({
                'profile': profile,
                'filter_result': filter_result,
                'reason': '; '.join(filter_result.filter_reasons)
            })
            continue
        
        # Determine track (Guidewire BA or Non-Guidewire BA)
        is_guidewire_track = True
        if filter_result:
            is_guidewire_track = filter_result.guidewire_track == "Guidewire BA"
        else:
            # Check if has Guidewire experience
            guidewire_terms = ["guidewire", "claimscenter", "policycenter", "billingcenter"]
            resume_lower = profile.raw_text.lower()
            skills_lower = [s.lower() for s in profile.primary_skills + profile.domain_experience]
            # Check if any guidewire term appears in any skill OR in resume text
            has_guidewire = any(any(term in skill for skill in skills_lower) for term in guidewire_terms) or any(term in resume_lower for term in guidewire_terms)
            is_guidewire_track = has_guidewire
        
        # Score candidate based on track
        score_breakdown = score_candidate(profile, requirements, is_guidewire_track)
        
        # Determine fit category
        if score_breakdown.final_score >= 70:
            fit_category = "Strong"
            reason = "High overall match with strong direct and adjacent skills"
        elif score_breakdown.final_score >= 50:
            fit_category = "Probable"
            reason = "Good potential match with some transferable skills"
        else:
            fit_category = "Weak"
            reason = "Limited match, may require significant training"
        
        # Generate adaptability reason (Toyota analogy)
        adaptability_reason = generate_adaptability_reason(profile, requirements, score_breakdown)
        
        # Generate suggested questions
        suggested_questions = generate_suggested_questions(profile, requirements)
        
        recommended_track = "Guidewire BA" if is_guidewire_track else "Non-Guidewire BA"
        
        ranked.append({
            'profile': profile,
            'score_breakdown': score_breakdown,
            'rank': 0,  # Will be set after sorting
            'fit_category': fit_category,
            'reason': reason,
            'adaptability_reason': adaptability_reason,
            'suggested_questions': suggested_questions,
            'filter_result': filter_result,
            'recommended_track': recommended_track
        })
    
    # Sort by final score (descending)
    ranked.sort(key=lambda x: x['score_breakdown'].final_score, reverse=True)
    
    # Add rank numbers
    for i, candidate in enumerate(ranked, 1):
        candidate['rank'] = i
    
    return ranked, filtered_out


def generate_adaptability_reason(profile: CandidateProfile, requirements: JobRequirements, score_breakdown: ScoreBreakdown) -> str:
    """
    Generate explanation of why candidate is adaptable (Toyota analogy).
    
    Args:
        profile: Candidate profile
        requirements: Job requirements
        score_breakdown: Score breakdown
        
    Returns:
        Adaptability explanation string
    """
    reasons = []
    
    # Check for ecosystem matches
    if "guidewire" in str(requirements.domain_requirements).lower():
        if any("claimscenter" in skill.lower() for skill in profile.primary_skills):
            reasons.append("Experience with Guidewire ClaimsCenter can adapt to PolicyCenter (similar ecosystem, same platform)")
        if any("policycenter" in skill.lower() for skill in profile.primary_skills):
            reasons.append("Strong Guidewire PolicyCenter experience matches requirements")
    
    # Check for adjacent skills
    if score_breakdown.adjacent_match_score > 50:
        reasons.append("Has transferable skills in the same technology ecosystem")
    
    # Experience-based adaptability
    if profile.years_of_experience >= 5:
        reasons.append(f"Extensive experience ({profile.years_of_experience:.1f} years) indicates strong learning capability")
    
    if not reasons:
        reasons.append("Candidate shows potential for adaptation based on overall profile")
    
    return " | ".join(reasons)


def generate_suggested_questions(profile: CandidateProfile, requirements: JobRequirements) -> List[str]:
    """
    Generate suggested interview questions based on candidate profile and requirements.
    
    Args:
        profile: Candidate profile
        requirements: Job requirements
        
    Returns:
        List of suggested questions
    """
    questions = []
    
    # Domain-specific questions
    if "guidewire" in str(requirements.domain_requirements).lower():
        if any("claimscenter" in skill.lower() for skill in profile.primary_skills):
            questions.append("How would your ClaimsCenter experience help you transition to PolicyCenter?")
        questions.append("Describe your experience with Guidewire integrations and APIs")
    
    # Skill-based questions
    if profile.primary_skills:
        top_skill = profile.primary_skills[0]
        questions.append(f"Tell me about a challenging project you worked on using {top_skill}")
    
    # Adaptability questions
    if profile.adjacent_skills:
        questions.append("How do you approach learning new technologies in the same ecosystem?")
    
    # Experience questions
    questions.append(f"Given your {profile.years_of_experience:.1f} years of experience, how do you adapt to new domains?")
    
    return questions[:5]  # Limit to 5 questions

