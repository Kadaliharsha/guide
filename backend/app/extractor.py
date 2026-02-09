"""
Candidate profile extraction from resume text using AI (OpenAI) or fallback logic.
"""
import os
import re
import hashlib
from typing import Optional
from .models import CandidateProfile

# Try to import OpenAI, but handle gracefully if not available
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("OpenAI not available, using fallback extraction logic")


def extract_with_openai(resume_text: str, resume_path: str) -> Optional[CandidateProfile]:
    """
    Extract candidate profile using OpenAI API.
    
    Args:
        resume_text: Raw resume text
        resume_path: Path to resume file
        
    Returns:
        CandidateProfile or None if extraction fails
    """
    if not OPENAI_AVAILABLE:
        return None
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    
    try:
        client = OpenAI(api_key=api_key)
        
        prompt = f"""Extract structured information from this resume. Return a JSON object with:
- name: Full name of the candidate (the person's actual name, NOT job titles, section headers, or program names)
  * DO NOT extract job titles like "Guidewire Business Analyst", "Senior Developer", "Project Manager"
  * DO NOT extract program/project names like "Policy Modernization Program", "Claims Transformation"
  * DO NOT extract section headers like "Core Skills", "Summary", "Experience"
  * Look for the person's actual name at the TOP of the resume (first 3-5 lines)
  * It should be 2-4 capitalized words like "John Smith", "Rahul Mehta", "Priya Nair"
  * If you cannot find a clear person's name, use "Unknown"
- email: Email address if found in the resume
- primary_skills: List of explicit technical skills mentioned (e.g., ["Java", "Python", "Guidewire ClaimsCenter"])
- adjacent_skills: List of related/transferable skills that could adapt to similar technologies (e.g., if they know ClaimsCenter, they could adapt to PolicyCenter)
- years_of_experience: Numeric value for total years of professional experience. Calculate from employment dates if not explicitly stated. Look for patterns like "5 years", "2018-2024", "since 2019", etc. If you cannot determine, use 0 but this should be rare.
- domain_experience: List of domain-specific experience (e.g., ["Guidewire ClaimsCenter", "BA work", "Insurance integrations"])

Resume text:
{resume_text[:4000]}

CRITICAL INSTRUCTIONS:
1. The "name" field MUST be the candidate's actual personal name (e.g., "Rahul Mehta", "John Smith"), NOT:
   - Job titles (Business Analyst, Developer, Manager, etc.)
   - Program/Project names (Policy Modernization, Claims Program, etc.)
   - Section headers (Core Skills, Summary, etc.)
   - If you see "Guidewire Business Analyst" or "Policy Modernization Program", that is NOT a name - look for the actual person's name above or below it
2. For "years_of_experience": Look carefully at employment dates, "X years of experience" mentions, or calculate from earliest to latest job dates. Only use 0 if absolutely no experience information is available.
3. Return only valid JSON, no markdown formatting."""

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a resume parser. Extract structured candidate information and return only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1000
        )
        
        import json
        result = json.loads(response.choices[0].message.content)
        
        # Generate ID from file path
        candidate_id = hashlib.md5(resume_path.encode()).hexdigest()[:12]
        
        # Extract location and notice period (fallback extraction if not in AI response)
        location = result.get("location")
        notice_period = result.get("notice_period_days")
        
        # If not provided by AI, try regex extraction
        if not location:
            location_patterns = [
                r'(?:location|based in|residing in|from)\s*:?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\s*(?:,?\s*(?:India|USA|UK|US))',
            ]
            for pattern in location_patterns:
                match = re.search(pattern, resume_text, re.IGNORECASE)
                if match:
                    location = match.group(1)
                    break
        
        if not notice_period:
            notice_patterns = [
                r'(\d+)\s*(?:days?|day)\s*(?:notice|notice period)',
                r'notice\s*(?:period)?\s*:?\s*(\d+)\s*(?:days?|day)',
                r'available\s*(?:in|after)\s*(\d+)\s*(?:days?|day)',
            ]
            for pattern in notice_patterns:
                match = re.search(pattern, resume_text, re.IGNORECASE)
                if match:
                    notice_period = int(match.group(1))
                    break
        
        # Extract email from result or resume text
        email = result.get("email")
        if not email:
            # Try to extract email from resume text using regex
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            email_match = re.search(email_pattern, resume_text)
            if email_match:
                email = email_match.group(0)
            else:
                email = None
        
        return CandidateProfile(
            id=candidate_id,
            name=result.get("name", "Unknown"),
            primary_skills=result.get("primary_skills", []),
            adjacent_skills=result.get("adjacent_skills", []),
            years_of_experience=float(result.get("years_of_experience", 0)),
            domain_experience=result.get("domain_experience", []),
            raw_text=resume_text,
            resume_path=resume_path,
            location=location,
            notice_period_days=notice_period,
            email=email
        )
    except Exception as e:
        print(f"OpenAI extraction failed: {e}")
        return None


def extract_with_fallback(resume_text: str, resume_path: str) -> CandidateProfile:
    """
    Fallback extraction using regex and pattern matching.
    This is used when OpenAI is not available.
    
    Args:
        resume_text: Raw resume text
        resume_path: Path to resume file
        
    Returns:
        CandidateProfile
    """
    # Generate ID from file path
    candidate_id = hashlib.md5(resume_path.encode()).hexdigest()[:12]
    
    # Extract name (usually in first few lines)
    # First, try to extract from filename (most reliable)
    name = "Unknown"
    filename = os.path.basename(resume_path)
    
    # Try extracting from filename first (usually more reliable)
    # Pattern 1: Resume1_Rahul_Mehta.pdf or Resume_1_Rahul_Mehta.pdf
    name_match = re.search(r'[Rr]esume\d*[_\s]+([A-Z][a-z]+(?:_[A-Z][a-z]+)+)', filename)
    if name_match:
        potential_name = name_match.group(1).replace('_', ' ')
        # Validate it looks like a name (2-4 words, reasonable length)
        words = potential_name.split()
        if 2 <= len(words) <= 4 and all(len(w) <= 15 for w in words):
            name = potential_name
    
    # If filename extraction didn't work, try from resume text
    if name == "Unknown":
        # Common resume section headers and job titles to skip
        skip_keywords = [
            "core skills", "technical skills", "skills", "summary", "objective", "experience",
            "education", "projects", "certifications", "achievements", "gap analysis",
            "work experience", "professional experience", "employment", "career",
            "contact", "phone", "email", "address", "linkedin", "github", "portfolio",
            "resume", "cv", "curriculum vitae", "profile", "overview"
        ]
        
        # Job title keywords that should NOT be treated as names
        job_title_keywords = [
            "analyst", "developer", "engineer", "manager", "architect", "consultant",
            "specialist", "lead", "senior", "junior", "associate", "director",
            "business analyst", "data analyst", "system analyst", "technical analyst",
            "software engineer", "project manager", "product manager", "program manager",
            "guidewire", "claims", "policy", "billing", "center", "modernization",
            "program", "project", "initiative", "transformation", "implementation"
        ]
        
        # Check first 20 lines more carefully
        lines = resume_text.split('\n')[:20]
        for i, line in enumerate(lines):
            line = line.strip()
            # Skip empty lines, too short, too long, or pure numbers
            if not line or len(line) < 3 or len(line) > 60 or line.isdigit():
                continue
            
            # Skip lines that are clearly section headers (often in all caps or have colons)
            line_lower = line.lower()
            if line.isupper() and len(line) > 10:
                continue
            if ':' in line and len(line.split(':')[0]) < 20:  # Likely a section header
                continue
            
            # Skip if it's a common section header
            if any(keyword in line_lower for keyword in skip_keywords):
                continue
            
            # CRITICAL: Skip if it contains job title keywords (like "Business Analyst", "Program", etc.)
            if any(job_keyword in line_lower for job_keyword in job_title_keywords):
                continue
            
            # Skip if it contains common resume keywords that aren't names
            if any(word in line_lower for word in ["years", "experience", "project", "skill", "certification", "degree", "bachelor", "master"]):
                continue
            
            # Skip lines with email or phone patterns
            if '@' in line or re.search(r'\+?\d{10,}', line):
                continue
            
            # Skip if line contains common business/technical terms (likely not a name)
            business_terms = ["center", "system", "platform", "solution", "service", "technology", 
                             "enterprise", "application", "software", "hardware", "infrastructure"]
            if any(term in line_lower for term in business_terms):
                continue
            
            # Look for name pattern: FirstName LastName or FirstName MiddleName LastName
            # Must be 2-4 words, each starting with capital letter
            # More flexible: allow some words to be all caps (like "VAN DER BERG")
            name_pattern = r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3}$|^[A-Z][a-z]+(?:\s+[A-Z][A-Z]+)*\s+[A-Z][a-z]+$'
            if re.match(name_pattern, line):
                # Additional check: should not be all caps (like "CORE SKILLS")
                if not line.isupper():
                    # Check if it looks like a real name (not a phrase)
                    words = line.split()
                    if len(words) >= 2 and len(words) <= 4:
                        # Skip if any word is too long (likely not a name) - names are usually short
                        if all(len(word) <= 15 for word in words):
                            # Additional validation: names usually don't have very long words
                            # and should have a mix of common name patterns
                            # Skip if all words are very long (likely a title/phrase)
                            if not all(len(word) > 10 for word in words):
                                # Prefer names in first 5 lines (more likely to be the actual name)
                                if i < 5 or name == "Unknown":
                                    name = line
                                if i < 5:  # If found in first 5 lines, trust it
                                    break
        
        # If still not found from text, try additional filename patterns
        if name == "Unknown":
            # Pattern 2: Any sequence of Capitalized_Words after Resume
            name_match = re.search(r'[Rr]esume[^_]*_([A-Z][a-z]+(?:_[A-Z][a-z]+)+)', filename)
            if name_match:
                potential_name = name_match.group(1).replace('_', ' ')
                words = potential_name.split()
                if 2 <= len(words) <= 4 and all(len(w) <= 15 for w in words):
                    name = potential_name
            else:
                # Pattern 3: Just look for Name_Name pattern anywhere in filename
                name_match = re.search(r'([A-Z][a-z]+_[A-Z][a-z]+)', filename)
                if name_match:
                    potential_name = name_match.group(1).replace('_', ' ')
                    words = potential_name.split()
                    if 2 <= len(words) <= 4 and all(len(w) <= 15 for w in words):
                        name = potential_name
    
    # Extract years of experience using multiple patterns
    years = 0.0
    
    # Pattern 1: "X years of experience" or "X+ years experience"
    years_patterns = [
        r'(\d+)\+?\s*(?:years?|yrs?|yr)\s*(?:of\s*)?(?:total\s*)?experience',
        r'(\d+)\+?\s*(?:years?|yrs?|yr)\s*(?:in|of)',
        r'experience[:\s]+(\d+)\+?\s*(?:years?|yrs?|yr)',
        r'(\d+)\+?\s*(?:years?|yrs?|yr)\s*(?:overall|total)',
    ]
    
    for pattern in years_patterns:
        years_match = re.search(pattern, resume_text, re.IGNORECASE)
        if years_match:
            years = float(years_match.group(1))
            break
    
    # Pattern 2: Calculate from employment dates if years not found
    if years == 0.0:
        # Look for date ranges in experience section - more comprehensive patterns
        # Pattern: "Jan 2020 - Present" or "2020 - 2024" or "Jan 2020 to Dec 2023"
        date_range_patterns = [
            # Full month names with year ranges
            r'(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})\s*(?:-|to|–|until)\s*(?:Present|Current|Now|(\d{4})|(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4}))',
            # Abbreviated month names
            r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{4})\s*(?:-|to|–|until)\s*(?:Present|Current|Now|(\d{4})|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{4}))',
            # Simple year ranges
            r'(\d{4})\s*(?:-|to|–|until)\s*(?:Present|Current|Now|(\d{4}))',
            # MM/YYYY or MM-YYYY formats
            r'(\d{1,2})[/-](\d{4})\s*(?:-|to|–|until)\s*(?:Present|Current|Now|(\d{1,2})[/-](\d{4}))',
            # "Joined", "Started", "From" patterns
            r'(?:Joined|Started|From|Since|Worked\s+from)\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)?\s*(\d{4})',
            r'(?:Joined|Started|From|Since|Worked\s+from)\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{4})',
            r'(?:Joined|Started|From|Since)\s+(\d{4})',
            # "YYYY to Present" or "YYYY - Present"
            r'(\d{4})\s+(?:to|-|–)\s+(?:Present|Current|Now|Till\s+date)',
        ]
        
        all_years = []
        earliest_year = None
        latest_year = None
        
        for pattern in date_range_patterns:
            matches = re.finditer(pattern, resume_text, re.IGNORECASE)
            for match in matches:
                # Extract all year groups from the match
                for i in range(1, match.lastindex + 1 if match.lastindex else 1):
                    if match.group(i) and match.group(i).isdigit():
                        year_str = match.group(i)
                        # Handle MM/YYYY format - take the year part
                        if '/' in year_str or '-' in year_str:
                            parts = re.split(r'[/-]', year_str)
                            if len(parts) == 2:
                                # If first part is > 12, it's likely YYYY-MM format
                                if int(parts[0]) > 12:
                                    year = int(parts[0])
                                else:
                                    year = int(parts[1])
                            else:
                                continue
                        else:
                            year = int(year_str)
                        
                        # Validate year is reasonable (between 1970 and 2030)
                        if 1970 <= year <= 2030:
                            all_years.append(year)
                            if earliest_year is None or year < earliest_year:
                                earliest_year = year
                            if latest_year is None or year > latest_year:
                                latest_year = year
        
        # If we found dates, calculate years
        if earliest_year:
            # Use current year as end if no end date found
            end_year = latest_year if latest_year and latest_year > earliest_year else 2024
            # Calculate total years
            calculated_years = float(end_year - earliest_year)
            # Cap at reasonable maximum (e.g., 50 years)
            years = max(0.0, min(calculated_years, 50.0))
        
        # Pattern 3: Look for "since XXXX" or "from XXXX" (fallback)
        if years == 0.0:
            since_patterns = [
                r'(?:since|from)\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)?\s*(\d{4})',
                r'(?:since|from)\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{4})',
                r'(?:since|from)\s+(\d{4})',
            ]
            for pattern in since_patterns:
                since_match = re.search(pattern, resume_text, re.IGNORECASE)
                if since_match and since_match.group(1):
                    start_year = int(since_match.group(1))
                    if 1970 <= start_year <= 2024:
                        years = max(0.0, float(2024 - start_year))
                        break
    
    # Common tech skills to look for
    common_skills = [
        "Java", "Python", "JavaScript", "React", "Angular", "Node.js", "SQL", "AWS", "Azure",
        "Guidewire", "ClaimsCenter", "PolicyCenter", "BillingCenter", "Integration", "API",
        "Spring", "Docker", "Kubernetes", "Git", "CI/CD", "Agile", "Scrum"
    ]
    
    primary_skills = []
    adjacent_skills = []
    domain_experience = []
    
    resume_lower = resume_text.lower()
    
    # Find explicit skills
    for skill in common_skills:
        if skill.lower() in resume_lower:
            primary_skills.append(skill)
            
            # Add adjacent skills based on ecosystem knowledge
            if "guidewire" in skill.lower() or "claimscenter" in skill.lower():
                adjacent_skills.extend(["PolicyCenter", "BillingCenter", "Guidewire Integration"])
                domain_experience.append(f"Guidewire {skill}")
            elif "policycenter" in skill.lower():
                adjacent_skills.extend(["ClaimsCenter", "BillingCenter", "Guidewire Integration"])
                domain_experience.append(f"Guidewire {skill}")
            elif "java" in skill.lower():
                adjacent_skills.extend(["Spring Boot", "J2EE", "Enterprise Java"])
            elif "python" in skill.lower():
                adjacent_skills.extend(["Django", "Flask", "Data Science"])
    
    # Look for BA/Integration experience
    if "business analyst" in resume_lower or "ba" in resume_lower:
        domain_experience.append("Business Analysis")
    if "integration" in resume_lower or "api" in resume_lower:
        domain_experience.append("System Integration")
    
    # Extract location (simple pattern matching)
    location = None
    location_patterns = [
        r'(?:location|based in|residing in|from)\s*:?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
        r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\s*(?:,?\s*(?:India|USA|UK|US))',
    ]
    for pattern in location_patterns:
        match = re.search(pattern, resume_text, re.IGNORECASE)
        if match:
            location = match.group(1)
            break
    
    # Extract notice period
    notice_period = None
    notice_patterns = [
        r'(\d+)\s*(?:days?|day)\s*(?:notice|notice period)',
        r'notice\s*(?:period)?\s*:?\s*(\d+)\s*(?:days?|day)',
        r'available\s*(?:in|after)\s*(\d+)\s*(?:days?|day)',
    ]
    for pattern in notice_patterns:
        match = re.search(pattern, resume_text, re.IGNORECASE)
        if match:
            notice_period = int(match.group(1))
            break
    
    # Extract email from resume text
    email = None
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    email_match = re.search(email_pattern, resume_text)
    if email_match:
        email = email_match.group(0)
    
    return CandidateProfile(
        id=candidate_id,
        name=name,
        primary_skills=list(set(primary_skills)),  # Remove duplicates
        adjacent_skills=list(set(adjacent_skills)),
        years_of_experience=years,
        domain_experience=list(set(domain_experience)),
        raw_text=resume_text,
        resume_path=resume_path,
        location=location,
        notice_period_days=notice_period,
        email=email
    )


def extract_profile(resume_text: str, resume_path: str) -> CandidateProfile:
    """
    Extract candidate profile, trying OpenAI first, then fallback.
    
    Args:
        resume_text: Raw resume text
        resume_path: Path to resume file
        
    Returns:
        CandidateProfile
    """
    # Try OpenAI first
    profile = extract_with_openai(resume_text, resume_path)
    if profile:
        return profile
    
    # Fallback to regex-based extraction
    return extract_with_fallback(resume_text, resume_path)

