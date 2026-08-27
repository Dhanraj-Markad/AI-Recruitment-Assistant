# AI Recruitment Assistant

## Overview
AI Recruitment Assistant is a web-based recruitment screening application built with Python and Streamlit. Recruiters can upload multiple PDF/DOCX resumes, enter a job description, compare skills, rank candidates, generate Gemini-based candidate analysis, and export results.

## Core Workflow
Multiple Resumes
→ Resume Text Extraction
→ Skill Matching
→ Match Score
→ Candidate Ranking
→ Gemini AI Analysis
→ Interview Questions
→ CSV / PDF Export

## Main Features
- Multiple PDF/DOCX resume upload
- Resume text extraction
- Skill extraction
- Job-description skill matching
- Candidate match score
- Automatic candidate ranking
- Strong / Moderate / Weak Match recommendation
- Gemini AI candidate analysis
- Strengths and missing-skill analysis
- Five AI-generated interview questions
- Candidate ranking CSV export
- Candidate AI analysis PDF export
- Premium dashboard-style interface

## Technology Stack
- Python
- Streamlit
- Pandas
- PyPDF2
- python-docx
- Google Gemini (`google-genai`)
- ReportLab

## Project Structure
```text
AI_Recruitment_Assistant/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── secrets.toml       # local only; never submit/share
├── screenshots/
└── venv/                  # local only; do not submit
```

## How to Run Locally
1. Open Command Prompt or VS Code terminal.
2. Go to the project folder:
   `cd C:\Users\marka\AI_Recruitment_Assistant`
3. Activate the environment:
   `venv\Scripts\activate`
4. Set your local Gemini secret in `.streamlit\secrets.toml`:
   `GEMINI_API_KEY = "YOUR_KEY"`
5. Run:
   `streamlit run app.py`
6. Open:
   `http://localhost:8501`

## Testing
Use multiple resumes and a job description. The application should produce:
- Candidate ranking
- Match score
- Recommendation
- Matched/missing skills
- Gemini analysis
- Interview questions
- CSV ranking download
- PDF AI analysis download

## Security
Never upload `.streamlit/secrets.toml`, API keys, passwords, or credentials to GitHub or Google Drive.
