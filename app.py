import streamlit as st
from PyPDF2 import PdfReader
from docx import Document
from google import genai
import re
import pandas as pd


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="AI Recruitment Assistant",
    page_icon="💼",
    layout="wide"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>

.main-title {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 4px;
}

.subtitle {
    font-size: 17px;
    color: #8b95a7;
    margin-bottom: 25px;
}

.section-title {
    font-size: 25px;
    font-weight: 700;
    margin-top: 12px;
    margin-bottom: 12px;
}

.metric-card {
    padding: 20px;
    border-radius: 14px;
    border: 1px solid rgba(128,128,128,0.2);
    background: rgba(255,255,255,0.03);
    text-align: center;
}

.metric-title {
    font-size: 14px;
    color: #9ca3af;
    margin-bottom: 8px;
}

.metric-value {
    font-size: 31px;
    font-weight: 800;
}

.top-card {
    padding: 24px;
    border-radius: 16px;
    border: 1px solid rgba(70,130,180,0.35);
    background: linear-gradient(
        135deg,
        rgba(70,130,180,0.14),
        rgba(100,80,180,0.08)
    );
    margin-top: 15px;
    margin-bottom: 25px;
}

.skill-pill {
    display: inline-block;
    padding: 6px 10px;
    margin: 4px 4px 4px 0;
    border-radius: 20px;
    background: rgba(75, 130, 220, 0.15);
    border: 1px solid rgba(75, 130, 220, 0.25);
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# GEMINI CLIENT
# =========================================================

client = genai.Client()


# =========================================================
# SESSION STATE
# =========================================================

if "candidates" not in st.session_state:
    st.session_state.candidates = []

if "job_description" not in st.session_state:
    st.session_state.job_description = ""

if "ai_analysis" not in st.session_state:
    st.session_state.ai_analysis = ""

if "selected_candidate" not in st.session_state:
    st.session_state.selected_candidate = None


# =========================================================
# SKILLS
# =========================================================

SKILLS = [
    "python",
    "sql",
    "java",
    "javascript",
    "html",
    "css",
    "excel",
    "power bi",
    "tableau",
    "pandas",
    "numpy",
    "matplotlib",
    "seaborn",
    "machine learning",
    "deep learning",
    "tensorflow",
    "pytorch",
    "scikit-learn",
    "flask",
    "django",
    "fastapi",
    "mongodb",
    "mysql",
    "git",
    "github",
    "aws",
    "azure",
    "docker"
]


# =========================================================
# RESUME EXTRACTION
# =========================================================

def extract_pdf_text(uploaded_file):
    reader = PdfReader(uploaded_file)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


def extract_docx_text(uploaded_file):
    document = Document(uploaded_file)

    return "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )


def extract_resume_text(uploaded_file):
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        return extract_pdf_text(uploaded_file)

    if filename.endswith(".docx"):
        return extract_docx_text(uploaded_file)

    return ""


# =========================================================
# SKILL EXTRACTION
# =========================================================

def extract_skills(text):
    text = text.lower()

    found_skills = []

    for skill in SKILLS:
        if re.search(
            r"\b" + re.escape(skill) + r"\b",
            text
        ):
            found_skills.append(skill)

    return found_skills


# =========================================================
# MATCH SCORE
# =========================================================

def calculate_match(resume_skills, job_skills):
    if not job_skills:
        return 0

    matched = set(resume_skills).intersection(
        set(job_skills)
    )

    return round(
        (len(matched) / len(set(job_skills))) * 100,
        2
    )


# =========================================================
# RECOMMENDATION
# =========================================================

def get_recommendation(score):
    if score >= 80:
        return "Strong Match"

    elif score >= 60:
        return "Moderate Match"

    return "Weak Match"


# =========================================================
# GEMINI ANALYSIS
# =========================================================

def generate_ai_analysis(
    candidate_name,
    resume_text,
    job_description,
    match_score,
    matched_skills,
    missing_skills
):

    prompt = f"""
You are an AI Recruitment Assistant.

Analyze this candidate against the job description.

Candidate:
{candidate_name}

Job Description:
{job_description}

Resume:
{resume_text}

Rule-Based Match Score:
{match_score}%

Matched Skills:
{", ".join(matched_skills) if matched_skills else "None"}

Missing Skills:
{", ".join(missing_skills) if missing_skills else "None"}

Provide these sections:

1. Candidate Summary
2. Why the Candidate Matches
3. Strengths
4. Missing or Weak Areas
5. Hiring Recommendation
6. Five Interview Questions

Hiring Recommendation must be one of:

Strong Match
Moderate Match
Weak Match

Do not invent qualifications that are not present in the resume.

Keep the response professional and concise.
"""

    response = client.interactions.create(
        model="gemini-3.5-flash",
        input=prompt
    )

    return response.output_text


# =========================================================
# TITLE
# =========================================================

st.markdown(
    '<div class="main-title">💼 AI Recruitment Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Upload multiple resumes and automatically rank candidates '
    'using skill matching and Gemini AI.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# INPUT AREA
# =========================================================

col1, col2 = st.columns(2)

with col1:
    st.subheader("📄 Upload Resumes")

    resumes = st.file_uploader(
        "Upload multiple PDF/DOCX resumes",
        type=["pdf", "docx"],
        accept_multiple_files=True
    )


with col2:
    st.subheader("💼 Job Description")

    job_description = st.text_area(
        "Enter job description",
        height=210,
        placeholder=(
            "Example: Looking for a Data Analyst with "
            "Python, SQL, Pandas, NumPy, Excel and Power BI."
        ),
        value=st.session_state.job_description
    )


st.divider()


# =========================================================
# ANALYZE BUTTON
# =========================================================

if st.button(
    "🔍 Analyze Candidates",
    type="primary"
):

    if not resumes:

        st.warning(
            "Please upload at least one resume."
        )

    elif not job_description.strip():

        st.warning(
            "Please enter a job description."
        )

    else:

        job_skills = extract_skills(
            job_description
        )

        candidates = []

        with st.spinner(
            "Analyzing candidates..."
        ):

            for resume in resumes:

                resume_text = extract_resume_text(
                    resume
                )

                resume_skills = extract_skills(
                    resume_text
                )

                matched_skills = sorted(
                    set(resume_skills)
                    .intersection(set(job_skills))
                )

                missing_skills = sorted(
                    set(job_skills)
                    .difference(set(resume_skills))
                )

                score = calculate_match(
                    resume_skills,
                    job_skills
                )

                recommendation = get_recommendation(
                    score
                )

                candidates.append({
                    "Candidate": resume.name,
                    "Match Score": score,
                    "Recommendation": recommendation,
                    "Matched Skills": matched_skills,
                    "Missing Skills": missing_skills,
                    "Resume Text": resume_text
                })


        candidates.sort(
            key=lambda x: x["Match Score"],
            reverse=True
        )


        for rank, candidate in enumerate(
            candidates,
            start=1
        ):
            candidate["Rank"] = rank


        st.session_state.candidates = candidates
        st.session_state.job_description = job_description
        st.session_state.ai_analysis = ""

        st.success(
            f"{len(candidates)} candidates analyzed successfully!"
        )


# =========================================================
# DASHBOARD
# =========================================================

if st.session_state.candidates:

    candidates = st.session_state.candidates

    total = len(candidates)

    strong = sum(
        1
        for c in candidates
        if c["Recommendation"] == "Strong Match"
    )

    moderate = sum(
        1
        for c in candidates
        if c["Recommendation"] == "Moderate Match"
    )

    weak = sum(
        1
        for c in candidates
        if c["Recommendation"] == "Weak Match"
    )


    # =====================================================
    # DASHBOARD METRICS
    # =====================================================

    st.markdown(
        '<div class="section-title">📊 Recruitment Dashboard</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">TOTAL CANDIDATES</div>
                <div class="metric-value">{total}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">STRONG MATCHES</div>
                <div class="metric-value">{strong}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c3:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">MODERATE MATCHES</div>
                <div class="metric-value">{moderate}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c4:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">WEAK MATCHES</div>
                <div class="metric-value">{weak}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


    # =====================================================
    # TOP CANDIDATE
    # =====================================================

    top = candidates[0]

    st.markdown(
        f"""
        <div class="top-card">
            <h3>🏆 Top Candidate</h3>
            <h2>{top["Candidate"]}</h2>
            <p>
                <strong>Match Score:</strong>
                {top["Match Score"]}%
                &nbsp;&nbsp; | &nbsp;&nbsp;
                <strong>Recommendation:</strong>
                {top["Recommendation"]}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


    # =====================================================
    # RANKING TABLE
    # =====================================================

    st.markdown(
        '<div class="section-title">🏆 Candidate Ranking</div>',
        unsafe_allow_html=True
    )

    ranking_df = pd.DataFrame([
        {
            "Rank": candidate["Rank"],
            "Candidate": candidate["Candidate"],
            "Match Score": f'{candidate["Match Score"]}%',
            "Recommendation": candidate["Recommendation"]
        }
        for candidate in candidates
    ])

    st.dataframe(
        ranking_df,
        use_container_width=True,
        hide_index=True
    )

    # =====================================================
    # DOWNLOAD CANDIDATE RANKING
    # =====================================================

    csv_data = ranking_df.to_csv(index=False)

    st.download_button(
        "📊 Download Candidate Ranking",
        data=csv_data,
        file_name="candidate_ranking.csv",
        mime="text/csv"
    )


    # =====================================================
    # CANDIDATE DETAILS
    # =====================================================

    st.markdown(
        '<div class="section-title">👤 Candidate Details</div>',
        unsafe_allow_html=True
    )

    candidate_names = [
        candidate["Candidate"]
        for candidate in candidates
    ]

    selected_name = st.selectbox(
        "Select candidate",
        candidate_names
    )

    selected_candidate = next(
        candidate
        for candidate in candidates
        if candidate["Candidate"] == selected_name
    )

    st.session_state.selected_candidate = selected_candidate


    # =====================================================
    # DETAIL METRICS
    # =====================================================

    d1, d2, d3 = st.columns(3)

    with d1:

        st.metric(
            "Match Score",
            f'{selected_candidate["Match Score"]}%'
        )

    with d2:

        st.metric(
            "Rank",
            selected_candidate["Rank"]
        )

    with d3:

        st.metric(
            "Recommendation",
            selected_candidate["Recommendation"]
        )


    # =====================================================
    # SKILLS
    # =====================================================

    skill1, skill2 = st.columns(2)

    with skill1:

        st.subheader("✅ Matched Skills")

        if selected_candidate["Matched Skills"]:

            for skill in selected_candidate["Matched Skills"]:

                st.markdown(
                    f'<span class="skill-pill">{skill.title()}</span>',
                    unsafe_allow_html=True
                )

        else:

            st.write(
                "No matching skills."
            )


    with skill2:

        st.subheader("❌ Missing Skills")

        if selected_candidate["Missing Skills"]:

            for skill in selected_candidate["Missing Skills"]:

                st.markdown(
                    f'<span class="skill-pill">{skill.title()}</span>',
                    unsafe_allow_html=True
                )

        else:

            st.write(
                "No major missing skills."
            )


    st.divider()


    # =====================================================
    # AI ANALYSIS
    # =====================================================

    if st.button(
        "🤖 Generate AI Analysis",
        type="secondary"
    ):

        with st.spinner(
            "Gemini is analyzing the candidate..."
        ):

            try:

                st.session_state.ai_analysis = (
                    generate_ai_analysis(
                        selected_candidate["Candidate"],
                        selected_candidate["Resume Text"],
                        st.session_state.job_description,
                        selected_candidate["Match Score"],
                        selected_candidate["Matched Skills"],
                        selected_candidate["Missing Skills"]
                    )
                )

            except Exception as e:

                st.error(
                    f"Gemini analysis failed: {e}"
                )


    # =====================================================
    # SHOW AI ANALYSIS
    # =====================================================

    if st.session_state.ai_analysis:

        st.markdown(
            '<div class="section-title">'
            '🤖 AI Recruitment Analysis'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            st.session_state.ai_analysis
        )


        # =================================================
        # DOWNLOAD AI ANALYSIS
        # =================================================

        report_text = (
            f"AI Recruitment Analysis\n\n"
            f"Candidate: "
            f"{selected_candidate['Candidate']}\n"
            f"Match Score: "
            f"{selected_candidate['Match Score']}%\n"
            f"Recommendation: "
            f"{selected_candidate['Recommendation']}\n\n"
            f"{st.session_state.ai_analysis}"
        )

        st.download_button(
            "📥 Download AI Analysis",
            data=report_text,
            file_name=(
                selected_candidate["Candidate"]
                .replace(".pdf", "")
                .replace(".docx", "")
                + "_AI_Analysis.txt"
            ),
            mime="text/plain"
        )