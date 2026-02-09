# Job Description (JD) Input - How It Works

## Overview

The RecruitAI system uses **Job Requirements** (JD) to rank and score candidates. Here's how it works:

## Three Ways to Provide JD

### 1. **Hardcoded Defaults** (Fallback)
- **Location**: `backend/app/scorer.py`
- **Default Values**:
  ```python
  DEFAULT_REQUIREMENTS = JobRequirements(
      required_skills=["Guidewire", "Java"],
      preferred_skills=["PolicyCenter", "Integration", "API"],
      domain_requirements=["Guidewire PolicyCenter"],
      min_experience=3.0
  )
  ```
- **When Used**: If no JD is provided via API or UI, the system uses these defaults
- **Purpose**: Ensures the system works out-of-the-box without configuration

### 2. **Via API** (Programmatic)
Two endpoints allow you to set JD programmatically:

#### A. POST `/process-resumes` (with requirements)
```json
{
  "folder_path": "resumes",
  "requirements": {
    "required_skills": ["Python", "FastAPI"],
    "preferred_skills": ["Docker", "AWS"],
    "domain_requirements": ["Backend Development"],
    "min_experience": 2.0
  }
}
```

#### B. POST `/requirements` (update separately)
```json
{
  "required_skills": ["React", "TypeScript"],
  "preferred_skills": ["Next.js", "GraphQL"],
  "domain_requirements": ["Frontend Development"],
  "min_experience": 3.0
}
```
- **Use Case**: Integration with other systems, automation, or API-first workflows

### 3. **Via Frontend UI** (NEW - User-Friendly)
- **Button**: "Set Job Requirements" in the dashboard
- **Features**:
  - Add/remove required skills
  - Add/remove preferred skills
  - Add/remove domain requirements
  - Set minimum years of experience
  - Visual skill tags with color coding
  - Auto re-ranks candidates after saving

## JD Structure

The `JobRequirements` model has 4 components:

```python
class JobRequirements(BaseModel):
    required_skills: List[str]      # Must-have skills (70% weight in direct match)
    preferred_skills: List[str]     # Nice-to-have skills (30% weight in direct match)
    domain_requirements: List[str] # Domain-specific (e.g., "Guidewire PolicyCenter")
    min_experience: Optional[float] # Minimum years of experience
```

## How JD Affects Scoring

### 1. **Direct Match Score** (40% of final score)
- Checks if candidate's `primary_skills` match JD requirements
- Required skills: 70% weight
- Preferred skills: 30% weight
- Example: If JD requires ["Java", "Python"] and candidate has both → high direct match

### 2. **Adjacent Match Score** (35% of final score)
- Checks for **transferable skills** (Toyota analogy)
- Uses skill ecosystem mappings:
  - ClaimsCenter → PolicyCenter (same Guidewire ecosystem)
  - Java → Spring Boot (same Java ecosystem)
- Example: JD requires "PolicyCenter", candidate has "ClaimsCenter" → high adjacent match

### 3. **Adaptability Score** (25% of final score)
- Based on:
  - Years of experience (vs. `min_experience`)
  - Skill diversity (number of unique skills)
  - Domain experience (relevant domain knowledge)
- Example: 5+ years experience + diverse skills → high adaptability

## Workflow Example

1. **Recruiter opens dashboard**
2. **Clicks "Set Job Requirements"**
3. **Enters JD**:
   - Required: ["Guidewire", "Java"]
   - Preferred: ["PolicyCenter", "Integration"]
   - Domain: ["Guidewire PolicyCenter"]
   - Min Experience: 3.0 years
4. **Clicks "Save Requirements & Re-rank"**
5. **System**:
   - Updates global `job_requirements`
   - Re-ranks all existing candidates
   - Updates scores and rankings
6. **Recruiter sees updated rankings** based on new JD

## Current State

✅ **Backend**: Fully supports JD via API  
✅ **Frontend**: NEW - UI component for JD input  
✅ **Scoring**: Uses JD in all three scoring components  
✅ **Re-ranking**: Automatically re-ranks when JD changes  

## Best Practices

1. **Set JD before processing resumes** for accurate initial ranking
2. **Update JD** when job requirements change
3. **Use specific skills** (e.g., "Guidewire PolicyCenter" not just "Guidewire")
4. **Include domain requirements** for better adaptability matching
5. **Set realistic min_experience** to filter appropriately

## Technical Details

- **Storage**: JD is stored in-memory (global variable `job_requirements`)
- **Persistence**: Not persisted to database (resets on server restart)
- **Validation**: Pydantic models ensure type safety
- **API**: RESTful endpoints with JSON request/response

## Future Enhancements

- [ ] Save multiple JD templates
- [ ] JD history/versioning
- [ ] Import JD from job posting text
- [ ] Database persistence for JD
- [ ] JD comparison (compare candidates against multiple JDs)

