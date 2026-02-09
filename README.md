# RecruitAI - AI-Assisted Recruitment System

**Specialized for Guidewire BA Hiring**

A decision-support tool for recruiters to rank and shortlist candidates from a folder containing resumes (PDF/DOCX). This system helps identify adaptable candidates beyond exact keyword matching, using an explainable scoring model.

**Specifically designed for Guidewire Business Analyst recruitment**, this tool recognizes transferable skills across Guidewire modules (ClaimsCenter ↔ PolicyCenter ↔ BillingCenter) using the "Toyota Analogy" - just as a driver who can drive a Toyota Innova can adapt to a Toyota Fortuner, a BA with ClaimsCenter experience can adapt to PolicyCenter.

> 📖 **See [GUIDEWIRE_SOLUTION.md](GUIDEWIRE_SOLUTION.md) for detailed explanation of how this solves Guidewire BA hiring challenges.**

## 🎯 Key Features

### Pre-Interview
- **Resume Parsing**: Automatically extracts text from PDF and DOCX files
- **Intelligent Profile Extraction**: Uses AI (OpenAI) or fallback logic to create structured candidate profiles
- **Explainable Scoring**: Three-component scoring system:
  - **Direct Match Score**: Exact skill matches
  - **Adjacent Match Score**: Transferable/related skills (Toyota analogy)
  - **Adaptability Score**: Learning potential based on experience and skill diversity
- **Candidate Ranking**: Automatically ranks candidates by weighted final score
- **Recruiter Dashboard**: Clean, modern UI for viewing and analyzing candidates
- **Detailed Candidate Views**: See why candidates are adaptable with suggested interview questions

### Real-Time Interview Support (NEW)
- **Live Interview Sessions**: Create and manage interview sessions for candidates
- **Real-Time Answer Evaluation**: AI-powered evaluation of candidate answers during interview
- **Competency Scoring**: Guidewire BA competency framework with live scoring:
  - Requirements Analysis
  - Stakeholder Management
  - Guidewire Configuration
  - Integration Design
  - Business Process Mapping
  - Testing & QA
  - Documentation
  - Problem Solving
- **Contextual Insights**: Surface relevant information from candidate's resume during interview
- **Dynamic Follow-up Questions**: Generate contextual follow-up questions based on answers
- **Real-Time Insights Panel**: See insights, red flags, and suggestions as interview progresses

## 🏗️ Architecture

### Backend (FastAPI)
- **Parser** (`parser.py`): Handles PDF/DOCX parsing using `pdfplumber` and `python-docx`
- **Extractor** (`extractor.py`): Extracts structured profiles using OpenAI API or regex fallback
- **Scorer** (`scorer.py`): Implements explainable scoring with three components
- **Interview Evaluator** (`interview_evaluator.py`): Real-time answer evaluation and competency scoring
- **Interview API** (`interview_api.py`): Interview session management and evaluation logic
- **API** (`api.py`): REST endpoints for processing resumes, candidates, and interviews

### Frontend (React)
- **CandidateTable**: Displays ranked candidates in a sortable table
- **CandidateDetail**: Modal view with full profile, score breakdown, and adaptability analysis
- **InterviewSession**: Real-time interview interface with live evaluation, insights, and competency scoring
- **JobRequirementsForm**: UI for setting job requirements/JD

## 📋 Prerequisites

- Python 3.8+
- Node.js 14+ and npm
- (Optional) OpenAI API key for enhanced profile extraction

## 🚀 Setup Instructions

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
```

### 3. Prepare Resumes Folder

Place your resume files (PDF/DOCX) in the `backend/resumes/` folder. The system will automatically scan this folder when processing resumes.

### 4. (Optional) Configure OpenAI API

If you have an OpenAI API key and want to use AI-powered profile extraction:

```bash
# Set environment variable
# On Windows:
set OPENAI_API_KEY=your_api_key_here
# On macOS/Linux:
export OPENAI_API_KEY=your_api_key_here
```

**Note**: The system works without an API key using fallback extraction logic.

## 🏃 Running the Application

### Start Backend Server

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### Start Frontend Development Server

```bash
cd frontend
npm start
```

The frontend will open at `http://localhost:3000`

## 📡 API Endpoints

### `POST /process-resumes`
Process resumes from the specified folder and rank candidates.

**Request Body:**
```json
{
  "folder_path": "resumes",
  "requirements": {
    "required_skills": ["Guidewire", "Java"],
    "preferred_skills": ["PolicyCenter", "Integration"],
    "domain_requirements": ["Guidewire PolicyCenter"],
    "min_experience": 3.0
  }
}
```

### `GET /candidates`
Get all ranked candidates (simplified view for table).

### `GET /candidates/{id}`
Get detailed information about a specific candidate.

### `GET /requirements`
Get current job requirements.

### `POST /requirements`
Update job requirements and re-rank candidates.

## 🎨 Design Decisions

### Explainable Scoring
- **No Black-Box ML**: All scoring logic is transparent and explainable
- **Weighted Components**: 40% direct match, 35% adjacent match, 25% adaptability
- **Toyota Analogy**: Candidates with similar ecosystem experience (e.g., ClaimsCenter) can adapt to related technologies (e.g., PolicyCenter)

### Adaptability Logic
The system identifies transferable skills based on:
- **Ecosystem Knowledge**: Experience in related technologies (e.g., Guidewire modules)
- **Skill Diversity**: Breadth of technical skills
- **Domain Experience**: Relevant domain knowledge (BA work, integrations)
- **Years of Experience**: Learning capability indicator

### Fallback Extraction
When OpenAI API is not available, the system uses:
- Regex patterns for name and experience extraction
- Keyword matching for common technical skills
- Heuristic-based adjacent skill inference

## 📊 Scoring Categories

- **Strong Fit** (Score ≥ 70): High overall match with strong direct and adjacent skills
- **Probable Fit** (Score 50-69): Good potential match with some transferable skills
- **Weak Fit** (Score < 50): Limited match, may require significant training

## 🔧 Customization

### Adjusting Job Requirements

You can customize job requirements via the API:

```python
# Example: Update requirements
POST /requirements
{
  "required_skills": ["Python", "FastAPI"],
  "preferred_skills": ["Docker", "AWS"],
  "domain_requirements": ["Backend Development"],
  "min_experience": 2.0
}
```

### Modifying Scoring Weights

Edit `backend/app/scorer.py` to adjust the scoring weights:

```python
weights = {
    'direct': 0.40,      # Direct match weight
    'adjacent': 0.35,    # Adjacent match weight
    'adaptability': 0.25 # Adaptability weight
}
```

## 🧪 Testing

### Test Resume Processing

1. Place sample resumes in `backend/resumes/`
2. Click "Process Resumes" in the frontend
3. View ranked candidates in the table
4. Click on a candidate to see detailed analysis

### API Testing

You can test the API directly using curl or Postman:

```bash
# Process resumes
curl -X POST http://localhost:8000/process-resumes \
  -H "Content-Type: application/json" \
  -d '{"folder_path": "resumes"}'

# Get candidates
curl http://localhost:8000/candidates
```

## 📝 Notes

- **Decision Support Tool**: This system assists recruiters but does NOT auto-select or auto-reject candidates
- **Scalability**: Designed for ~1000 resumes. For larger datasets, consider adding database persistence
- **File Formats**: Currently supports PDF and DOCX. DOC files are not directly supported but can be converted to DOCX

## 🐛 Troubleshooting

### Backend Issues

- **Import Errors**: Ensure you're in the virtual environment and all dependencies are installed
- **Resume Parsing Fails**: Check that files are valid PDF/DOCX and not corrupted
- **OpenAI Errors**: System will automatically fall back to regex-based extraction

### Frontend Issues

- **CORS Errors**: Ensure backend is running and CORS is enabled (already configured)
- **API Connection**: Verify backend is running on port 8000

## 📄 License

This project is a prototype for demonstration purposes.

## 🤝 Contributing

This is a prototype system. For production use, consider:
- Adding database persistence
- Implementing authentication
- Adding more sophisticated NLP for skill extraction
- Supporting additional file formats
- Adding export functionality (CSV, PDF reports)

