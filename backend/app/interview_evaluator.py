"""
Real-time interview evaluation and competency scoring for Guidewire BA interviews.
"""
import os
from typing import List, Dict
from .models import (
    CandidateProfile, 
    CompetencyScore, 
    InterviewInsight,
    AnswerEvaluation,
    GUIDEWIRE_BA_COMPETENCIES
)

# Try to import OpenAI
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


def evaluate_answer_with_ai(
    answer_text: str,
    question: str,
    candidate_profile: CandidateProfile,
    conversation_history: List[Dict[str, str]] = None
) -> AnswerEvaluation:
    """
    Evaluate a candidate's answer using AI and return competency scores and insights.
    
    Args:
        answer_text: The candidate's answer
        question: The question that was asked
        candidate_profile: Candidate's profile from resume
        conversation_history: Previous Q&A pairs for context
        
    Returns:
        AnswerEvaluation with scores, insights, and follow-up questions
    """
    if conversation_history is None:
        conversation_history = []
    
    # Try AI evaluation first
    if OPENAI_AVAILABLE:
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            try:
                return evaluate_with_openai(
                    answer_text, question, candidate_profile, conversation_history, api_key
                )
            except Exception as e:
                print(f"OpenAI evaluation failed: {e}, falling back to rule-based")
    
    # Fallback to rule-based evaluation
    return evaluate_with_rules(answer_text, question, candidate_profile, conversation_history)


def evaluate_with_openai(
    answer_text: str,
    question: str,
    candidate_profile: CandidateProfile,
    conversation_history: List[Dict[str, str]],
    api_key: str
) -> AnswerEvaluation:
    """Evaluate answer using OpenAI API."""
    client = OpenAI(api_key=api_key)
    
    # Build context from candidate profile
    profile_context = f"""
Candidate Profile:
- Name: {candidate_profile.name}
- Primary Skills: {', '.join(candidate_profile.primary_skills)}
- Domain Experience: {', '.join(candidate_profile.domain_experience)}
- Years of Experience: {candidate_profile.years_of_experience}
"""
    
    # Build conversation history context
    history_context = ""
    if conversation_history:
        history_context = "\nPrevious Q&A:\n"
        for item in conversation_history[-3:]:  # Last 3 Q&A pairs
            history_context += f"Q: {item.get('question', '')}\nA: {item.get('answer', '')}\n"
    
    prompt = f"""You are an expert Guidewire Business Analyst interviewer evaluating a candidate's answer.

{profile_context}
{history_context}

Current Question: {question}
Candidate's Answer: {answer_text}

Evaluate this answer and provide:
1. Competency scores (0-100) for each Guidewire BA competency:
   - Requirements Analysis
   - Stakeholder Management
   - Guidewire Configuration
   - Integration Design
   - Business Process Mapping
   - Testing & QA
   - Documentation
   - Problem Solving

2. Real-time insights (surface relevant information from their resume/profile)
3. Follow-up questions (2-3 contextual questions based on their answer)
4. Overall assessment (brief summary)

Return JSON format:
{{
    "competency_scores": [
        {{"competency": "Requirements Analysis", "score": 85, "evidence": "...", "confidence": 0.9}},
        ...
    ],
    "insights": [
        {{"type": "context", "message": "...", "priority": "high", "related_competency": "Guidewire Configuration"}},
        ...
    ],
    "follow_up_questions": ["...", "..."],
    "overall_assessment": "..."
}}"""

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "You are an expert Guidewire BA interviewer. Evaluate answers and provide structured JSON responses."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=1500
    )
    
    import json
    result = json.loads(response.choices[0].message.content)
    
    competency_scores = [
        CompetencyScore(**score) for score in result.get("competency_scores", [])
    ]
    insights = [
        InterviewInsight(**insight) for insight in result.get("insights", [])
    ]
    
    return AnswerEvaluation(
        answer_text=answer_text,
        question=question,
        competency_scores=competency_scores,
        insights=insights,
        follow_up_questions=result.get("follow_up_questions", []),
        overall_assessment=result.get("overall_assessment", "")
    )


def evaluate_with_rules(
    answer_text: str,
    question: str,
    candidate_profile: CandidateProfile,
    conversation_history: List[Dict[str, str]]
) -> AnswerEvaluation:
    """Rule-based evaluation fallback when AI is not available."""
    answer_lower = answer_text.lower()
    question_lower = question.lower()
    
    competency_scores = []
    insights = []
    follow_up_questions = []
    
    # Score competencies based on keywords and answer quality
    for competency in GUIDEWIRE_BA_COMPETENCIES:
        score = 0
        evidence = ""
        confidence = 0.5
        
        # Requirements Analysis
        if "requirements" in competency.lower():
            if any(word in answer_lower for word in ["requirement", "analyze", "gather", "document", "stakeholder"]):
                score = 70
                evidence = "Mentioned requirements-related activities"
            if "guidewire" in answer_lower and "requirement" in answer_lower:
                score = 85
                evidence = "Demonstrated Guidewire requirements experience"
        
        # Guidewire Configuration
        elif "configuration" in competency.lower() or "guidewire" in competency.lower():
            guidewire_terms = ["policycenter", "claimscenter", "billingcenter", "guidewire", "config", "setup"]
            matches = sum(1 for term in guidewire_terms if term in answer_lower)
            if matches > 0:
                score = min(90, 60 + (matches * 10))
                evidence = f"Mentioned {matches} Guidewire-related terms"
            # Check if candidate profile has Guidewire experience
            if any("guidewire" in skill.lower() for skill in candidate_profile.primary_skills):
                score = max(score, 75)
                insights.append(InterviewInsight(
                    type="context",
                    message=f"Candidate has {', '.join([s for s in candidate_profile.primary_skills if 'guidewire' in s.lower()])} experience - verify depth",
                    priority="high",
                    related_competency="Guidewire Configuration"
                ))
        
        # Integration Design
        elif "integration" in competency.lower():
            if any(word in answer_lower for word in ["integration", "api", "interface", "connect", "integrate"]):
                score = 75
                evidence = "Mentioned integration-related work"
        
        # Stakeholder Management
        elif "stakeholder" in competency.lower():
            if any(word in answer_lower for word in ["stakeholder", "client", "business", "user", "communicate"]):
                score = 70
                evidence = "Demonstrated stakeholder interaction"
        
        # Problem Solving
        elif "problem" in competency.lower():
            if any(word in answer_lower for word in ["problem", "challenge", "issue", "solve", "solution"]):
                score = 75
                evidence = "Demonstrated problem-solving approach"
        
        # Testing & QA
        elif "testing" in competency.lower() or "qa" in competency.lower():
            if any(word in answer_lower for word in ["test", "qa", "quality", "validate", "verify"]):
                score = 70
                evidence = "Mentioned testing/QA activities"
        
        # Documentation
        elif "documentation" in competency.lower():
            if any(word in answer_lower for word in ["document", "spec", "write", "create"]):
                score = 65
                evidence = "Mentioned documentation activities"
        
        # Business Process Mapping
        elif "process" in competency.lower():
            if any(word in answer_lower for word in ["process", "workflow", "business process", "map"]):
                score = 70
                evidence = "Mentioned business process work"
        
        if score > 0:
            competency_scores.append(CompetencyScore(
                competency=competency,
                score=float(score),
                evidence=evidence,
                confidence=confidence
            ))
    
    # Generate contextual insights from resume
    if candidate_profile.domain_experience:
        insights.append(InterviewInsight(
            type="context",
            message=f"Candidate has experience with: {', '.join(candidate_profile.domain_experience[:3])}",
            priority="medium",
            related_competency=None
        ))
    
    # Generate follow-up questions
    if "guidewire" in answer_lower:
        follow_up_questions.append("Can you walk me through a specific Guidewire configuration you've worked on?")
    if "integration" in answer_lower:
        follow_up_questions.append("What challenges did you face during integration, and how did you overcome them?")
    if "requirement" in answer_lower:
        follow_up_questions.append("How do you handle conflicting requirements from different stakeholders?")
    
    # Overall assessment
    avg_score = sum(c.score for c in competency_scores) / len(competency_scores) if competency_scores else 0
    if avg_score >= 80:
        assessment = "Strong answer demonstrating relevant experience and knowledge."
    elif avg_score >= 60:
        assessment = "Good answer with some relevant points. Consider probing deeper."
    else:
        assessment = "Answer lacks depth. Follow up to explore candidate's experience further."
    
    return AnswerEvaluation(
        answer_text=answer_text,
        question=question,
        competency_scores=competency_scores,
        insights=insights,
        follow_up_questions=follow_up_questions[:3],
        overall_assessment=assessment
    )


def generate_contextual_insight(
    answer_text: str,
    candidate_profile: CandidateProfile,
    question: str
) -> List[InterviewInsight]:
    """
    Generate contextual insights by comparing answer with candidate's resume/profile.
    """
    insights = []
    answer_lower = answer_text.lower()
    
    # Check for skill mentions that match resume
    for skill in candidate_profile.primary_skills:
        if skill.lower() in answer_lower:
            insights.append(InterviewInsight(
                type="context",
                message=f"Candidate mentioned {skill} - matches resume. Verify depth of experience.",
                priority="medium",
                related_competency=None
            ))
    
    # Check for inconsistencies
    if candidate_profile.years_of_experience >= 5:
        if "junior" in answer_lower or "entry" in answer_lower:
            insights.append(InterviewInsight(
                type="red_flag",
                message="Candidate with 5+ years experience mentioned junior-level work - probe for senior experience",
                priority="high",
                related_competency=None
            ))
    
    # Check for Guidewire module transitions
    if any("claimscenter" in exp.lower() for exp in candidate_profile.domain_experience):
        if "policycenter" in answer_lower:
            insights.append(InterviewInsight(
                type="insight",
                message="Candidate has ClaimsCenter experience and mentioned PolicyCenter - good adaptability indicator (Toyota analogy)",
                priority="high",
                related_competency="Guidewire Configuration"
            ))
    
    return insights

