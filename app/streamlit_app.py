import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import tempfile
import plotly.express as px
import ast
from collections import Counter
import json
import shutil
import pandas as pd
import streamlit as st

from database.crud import (
    save_resume_history,
    get_resume_history,
    save_job_recommendation_history,
    get_job_recommendation_history,
    get_recommended_jobs_by_history,
    create_job,
    get_hr_jobs,
    get_all_jobs_from_db,
    apply_to_job,
    get_candidate_applications,
    get_applications_for_hr,
    get_all_applications,
    update_application_status,
    count_applications,
    count_applications_by_status,
    count_users_by_role,
    count_all_users,
    schedule_interview,
    update_interview_feedback,
    get_interviews_for_hr,
    get_all_interviews,
    create_question,
    get_question_bank,
    assign_question_to_application,
    get_assigned_questions,
    count_interviews,
    get_all_users,
    delete_user,
    delete_job,
    delete_application,
    delete_interview,
    delete_question,
    get_all_jobs_admin,
    get_all_questions_admin,
    count_jobs,
    count_questions,
    get_application_status_summary,
    get_job_application_summary,
    get_score_distribution,
    get_hr_activity_summary,
    get_recent_applications,
    get_interview_decision_summary,
    save_or_update_candidate_profile,
    get_candidate_profile,
    save_candidate_resume,
    get_candidate_resumes,
    set_default_resume,
    delete_candidate_resume,
    get_default_resume,
    update_job,
    get_job_by_id,
    get_applicants_by_job,
    count_applicants_by_job,
    get_job_score_summary
)
from database.database import init_db
from database.auth import login_user, register_user, is_valid_email
from utils.session import (
    init_session,
    login_session,
    logout_session,
)

from src.email_service import send_email
from src.parsers.resume_parser import parse_resume_metadata
from src.recommendation.feedback_engine import generate_resume_feedback
from src.recommendation.recommendation_engine import recommend_jobs
from src.interview.interview_pipeline import create_interview_pipeline
from src.features.ats_score_engine import calculate_ats_score, ats_breakdown
from src.recommendation.learning_path_engine import generate_learning_path
from src.llm.llm_feedback import generate_ai_resume_feedback
from src.llm.llm_interview import generate_ai_interview_questions

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🤖",
    layout="wide"
)

init_db()
init_session()

st.markdown("""
<style>

/* =========================================================
   GLOBAL APP BACKGROUND
========================================================= */

.stApp {
    background:
        radial-gradient(circle at 15% 20%, rgba(124, 58, 237, 0.18), transparent 30%),
        radial-gradient(circle at 85% 25%, rgba(14, 165, 233, 0.16), transparent 28%),
        radial-gradient(circle at 50% 85%, rgba(16, 185, 129, 0.10), transparent 30%),
        linear-gradient(135deg, #030712 0%, #07111f 48%, #0b1220 100%);
    color: #F8FAFC;
}

/* Futuristic background grid */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image:
        linear-gradient(rgba(255,255,255,0.025) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,0.025) 1px, transparent 1px);
    background-size: 42px 42px;
    mask-image: linear-gradient(to bottom, rgba(0,0,0,0.9), transparent);
    z-index: 0;
}

/* =========================================================
   MAIN CONTENT WIDTH
========================================================= */

.main .block-container {
    max-width: 1180px;
    padding-top: 2.5rem;
    padding-bottom: 4rem;
    padding-left: 2rem;
    padding-right: 2rem;
    margin: 0 auto;
}

/* =========================================================
   SIDEBAR
========================================================= */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        rgba(3, 7, 18, 0.98) 0%,
        rgba(15, 23, 42, 0.98) 100%
    );
    border-right: 1px solid rgba(148, 163, 184, 0.15);
    box-shadow: 15px 0 45px rgba(0,0,0,0.25);
}

/* =========================================================
   HEADINGS
========================================================= */

h1, h2, h3 {
    color: #FFFFFF;
    letter-spacing: -0.02em;
}

h1 {
    font-size: 3rem !important;
    font-weight: 900 !important;
}

h2 {
    font-size: 2rem !important;
    font-weight: 800 !important;
    margin-top: 2.2rem !important;
    margin-bottom: 1.2rem !important;
}

h3 {
    font-size: 1.35rem !important;
    font-weight: 750 !important;
}

/* =========================================================
   HERO SECTION
========================================================= */

.hero {
    position: relative;
    padding: 68px 58px;
    border-radius: 30px;
    text-align: center;
    overflow: hidden;

    background:
        linear-gradient(
            135deg,
            rgba(124, 58, 237, 0.28),
            rgba(14, 165, 233, 0.18),
            rgba(16, 185, 129, 0.10)
        );

    border: 1px solid rgba(255,255,255,0.14);
    box-shadow:
        0 30px 80px rgba(0,0,0,0.40),
        0 0 60px rgba(124,58,237,0.18),
        inset 0 1px 0 rgba(255,255,255,0.08);

    backdrop-filter: blur(16px);
}

.hero::before {
    content: "";
    position: absolute;
    width: 340px;
    height: 340px;
    left: -100px;
    top: -150px;
    border-radius: 50%;
    background: rgba(124,58,237,0.22);
    filter: blur(80px);
}

.hero::after {
    content: "";
    position: absolute;
    width: 320px;
    height: 320px;
    right: -100px;
    bottom: -160px;
    border-radius: 50%;
    background: rgba(14,165,233,0.20);
    filter: blur(80px);
}

.hero h1 {
    position: relative;
    z-index: 2;
    font-size: 3.5rem !important;
    line-height: 1.08;
    margin-bottom: 18px;
    background: linear-gradient(90deg, #FFFFFF, #C4B5FD, #7DD3FC);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero p {
    position: relative;
    z-index: 2;
    max-width: 860px;
    margin: 0 auto;
    font-size: 1.15rem !important;
    line-height: 1.8;
    color: #CBD5E1 !important;
}

/* =========================================================
   CARDS
========================================================= */

.card {
    min-height: 300px;
    padding: 34px 30px;
    border-radius: 24px;

    background:
        linear-gradient(
            145deg,
            rgba(15, 23, 42, 0.92),
            rgba(17, 24, 39, 0.88)
        );

    border: 1px solid rgba(148, 163, 184, 0.14);
    box-shadow:
        0 18px 45px rgba(0,0,0,0.30),
        inset 0 1px 0 rgba(255,255,255,0.04);

    transition:
        transform 0.28s ease,
        border-color 0.28s ease,
        box-shadow 0.28s ease;

    backdrop-filter: blur(14px);
}

.card:hover {
    transform: translateY(-8px);
    border-color: rgba(56, 189, 248, 0.55);
    box-shadow:
        0 28px 60px rgba(0,0,0,0.38),
        0 0 35px rgba(14,165,233,0.16);
}

.card h3 {
    font-size: 1.45rem !important;
    margin-bottom: 18px;
    color: #F8FAFC;
}

.card p,
.card li {
    font-size: 1rem;
    line-height: 1.75;
    color: #CBD5E1;
}

.card ul {
    padding-left: 1.25rem;
    margin-bottom: 0;
}

.card li {
    margin-bottom: 8px;
}

/* =========================================================
   ROLE DETAIL CARDS
========================================================= */

.role-card {
    min-height: 420px;
    padding: 38px 36px;
    border-radius: 26px;

    background:
        linear-gradient(
            145deg,
            rgba(15, 23, 42, 0.96),
            rgba(30, 41, 59, 0.88)
        );

    border: 1px solid rgba(124, 58, 237, 0.22);
    box-shadow:
        0 22px 55px rgba(0,0,0,0.32),
        0 0 40px rgba(124,58,237,0.08);
}

.role-card h3 {
    font-size: 1.6rem !important;
    margin-bottom: 16px;
}

.role-card p,
.role-card li {
    font-size: 1.04rem;
    line-height: 1.8;
    color: #CBD5E1;
}

.role-card li {
    margin-bottom: 9px;
}

/* =========================================================
   FEATURE STRIP
========================================================= */

.feature-strip {
    padding: 24px 26px;
    border-radius: 20px;
    text-align: center;

    background:
        linear-gradient(
            135deg,
            rgba(14,165,233,0.12),
            rgba(124,58,237,0.12)
        );

    border: 1px solid rgba(255,255,255,0.10);
    box-shadow: 0 14px 35px rgba(0,0,0,0.24);
}

.feature-strip h3 {
    margin-bottom: 10px;
}

.feature-strip p {
    color: #CBD5E1;
    font-size: 1rem;
    line-height: 1.7;
}

/* =========================================================
   BADGES
========================================================= */

.badge {
    display: inline-block;
    padding: 9px 15px;
    margin: 5px;
    border-radius: 999px;
    background: rgba(124,58,237,0.18);
    border: 1px solid rgba(124,58,237,0.55);
    color: #DDD6FE;
    font-size: 14px;
}

/* =========================================================
   INFO BOXES
========================================================= */

.success-box,
.warning-box,
.info-box {
    padding: 17px 18px;
    border-radius: 16px;
    line-height: 1.65;
}

.success-box {
    background: rgba(16,185,129,0.14);
    border: 1px solid rgba(16,185,129,0.45);
}

.warning-box {
    background: rgba(245,158,11,0.14);
    border: 1px solid rgba(245,158,11,0.45);
}

.info-box {
    background: rgba(14,165,233,0.14);
    border: 1px solid rgba(14,165,233,0.45);
}

/* =========================================================
   BUTTONS
========================================================= */

.stButton > button {
    min-height: 48px;
    border-radius: 14px;
    background: linear-gradient(90deg, #7C3AED, #0EA5E9);
    color: white;
    border: none;
    padding: 0.8rem 1.4rem;
    font-weight: 750;
    font-size: 0.98rem;
    transition: 0.25s ease;
    box-shadow: 0 10px 28px rgba(14,165,233,0.20);
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 16px 36px rgba(14,165,233,0.34);
}

/* =========================================================
   METRICS
========================================================= */

[data-testid="stMetric"] {
    min-height: 145px;
    display: flex;
    justify-content: center;
    flex-direction: column;
    background:
        linear-gradient(
            145deg,
            rgba(15,23,42,0.94),
            rgba(30,41,59,0.88)
        );
    padding: 24px;
    border-radius: 20px;
    border: 1px solid rgba(255,255,255,0.10);
    box-shadow: 0 16px 35px rgba(0,0,0,0.25);
}

/* =========================================================
   TABS
========================================================= */

button[data-baseweb="tab"] {
    font-size: 1rem !important;
    font-weight: 700 !important;
    padding: 14px 18px !important;
}

/* =========================================================
   DIVIDERS
========================================================= */

hr {
    border: none;
    height: 1px;
    background: linear-gradient(
        90deg,
        transparent,
        rgba(148,163,184,0.35),
        transparent
    );
    margin: 2.2rem 0;
}

/* =========================================================
   RESPONSIVE
========================================================= */

@media (max-width: 900px) {
    .main .block-container {
        max-width: 94%;
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero {
        padding: 42px 24px;
    }

    .hero h1 {
        font-size: 2.4rem !important;
    }

    .hero p {
        font-size: 1rem !important;
    }

    .card,
    .role-card {
        min-height: auto;
    }
}

</style>
""", unsafe_allow_html=True)

def show_login_register():
    st.markdown("""
    <h1 style='text-align:center; color:#38bdf8;'>Smart AI</h1>
    <h3 style='text-align:center; color:#cbd5e1;'>AI Resume Analyzer & Interview Pipeline</h3>
    """, unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")

        if st.button("Login", use_container_width=True):
            success, message, user = login_user(email, password)

            if success:
                login_session(user)
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    with tab2:
        full_name = st.text_input("Full Name")
        reg_email = st.text_input("Email", key="reg_email")
        reg_password = st.text_input("Password", type="password", key="reg_password")
        confirm_password = st.text_input("Confirm Password", type="password")
        role = st.selectbox("Role", ["Candidate", "HR", "Admin"])

        if st.button("Create Account", use_container_width=True):
            if not full_name or not reg_email or not reg_password or not confirm_password:
                st.error("Please fill all fields.")

            elif not is_valid_email(reg_email):
                st.error("Invalid email address.")

            elif len(reg_password) < 6:
                st.error("Password must be at least 6 characters.")

            elif reg_password != confirm_password:
                st.error("Passwords do not match.")

            else:
                success, message = register_user(
                    full_name,
                    reg_email,
                    reg_password,
                    role
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)


if not st.session_state.logged_in:
    show_login_register()
    st.stop()

st.sidebar.markdown("## 🤖 Smart AI")
st.sidebar.caption("AI Resume Analyzer + Recruitment Pipeline")

role = st.session_state.role

st.sidebar.success(f"Logged in as: {st.session_state.full_name}")
st.sidebar.info(f"Role: {role}")

if role == "Candidate":
    page_options = [
        "🏠 Home",
        "👤 Candidate Profile",
        "📄 Resume Analysis",
        "🎯 Job Recommendations",
        "📝 Apply to Jobs",
        "ℹ About"
    ]

elif role == "HR":
    page_options = [
        "🏠 Home",
        "🏢 HR Job Posting",
        "🛠 HR Job Management",
        "👥 Candidate Ranking",
        "🗓 Interview Management",
        "🧠 Question Bank",
        "📊 Analytics Dashboard",
        "ℹ About"
    ]

elif role == "Admin":
    page_options = [
        "🏠 Home",
        "👤 Candidate Profile",
        "📄 Resume Analysis",
        "🎯 Job Recommendations",
        "📝 Apply to Jobs",
        "🏢 HR Job Posting",
        "🛠 HR Job Management",
        "👥 Candidate Ranking",
        "🗓 Interview Management",
        "🧠 Question Bank",
        "📊 Analytics Dashboard",
        "🛡 Admin Management",
        "ℹ About"
    ]

else:
    page_options = ["🏠 Home", "ℹ About"]

page = st.sidebar.radio("Navigation", page_options)

if st.sidebar.button("Logout"):
    logout_session()
    st.rerun()


def save_uploaded_file(uploaded_file):
    suffix = Path(uploaded_file.name).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.read())
        return tmp.name

def save_resume_permanently(uploaded_file, user_id):
    upload_dir = PROJECT_ROOT / "uploads" / "resumes" / str(user_id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_path = upload_dir / uploaded_file.name

    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return str(file_path)

def show_skill_badges(skills):
    if not skills:
        st.write("No skills detected.")
        return

    html = ""
    for skill in skills:
        html += f"<span class='badge'>{skill}</span>"
    st.markdown(html, unsafe_allow_html=True)

def generate_candidate_email(candidate_name, job_title, company, decision, interview_date=None, interview_time=None, interview_mode=None, meeting_link=None, reason=None):
    if decision == "Interview":
        return f"""
Subject: Interview Invitation for {job_title} at {company}

Dear {candidate_name},

Thank you for applying for the position of {job_title} at {company}.

We are pleased to inform you that your profile has been shortlisted for the next stage of our hiring process. Based on your resume, skills, and application score, we would like to invite you for an interview.

Interview Details:
Date: {interview_date}
Time: {interview_time}
Mode: {interview_mode}
Meeting Link / Location: {meeting_link}

Please make sure to be available on time and prepare to discuss your technical skills, projects, experience, and understanding of the role.

Best regards,
HR Team
{company}
"""

    if decision == "Hired":
        return f"""
Subject: Selection Update for {job_title} at {company}

Dear {candidate_name},

Congratulations!

We are pleased to inform you that you have been selected for the position of {job_title} at {company}. Your skills, experience, and interview performance matched our requirements strongly.

Our HR team will contact you soon with the next steps regarding documentation, joining details, and onboarding.

Best regards,
HR Team
{company}
"""

    if decision == "Rejected":
        return f"""
Subject: Application Update for {job_title} at {company}

Dear {candidate_name},

Thank you for applying for the position of {job_title} at {company}.

After carefully reviewing your resume, application score, and overall fit for the role, we regret to inform you that you have not been selected for this position.

Reason:
{reason if reason else "Your current profile did not fully match the required skills, experience, or role-specific expectations for this position."}

We encourage you to continue improving your skills and apply again for future opportunities that better match your profile.

Best regards,
HR Team
{company}
"""

    return ""

def extract_email_subject(email_text):
    lines = email_text.strip().splitlines()

    for line in lines:
        if line.lower().startswith("subject:"):
            return line.replace("Subject:", "").strip()

    return "Application Update"


def clean_email_body(email_text):
    lines = email_text.strip().splitlines()

    cleaned_lines = [
        line for line in lines
        if not line.lower().startswith("subject:")
    ]

    return "\n".join(cleaned_lines).strip()

if page == "🏠 Home":
    st.markdown("""
    <div class="hero">
        <h1>Smart AI Resume Analyzer & Recruitment Pipeline</h1>
        <p>
        A complete AI-powered recruitment ecosystem that brings together resume
        intelligence, ATS evaluation, hybrid job matching, candidate ranking,
        interview automation, live analytics, email communication, and
        administrative control in one unified platform.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    st.markdown("## Complete Recruitment Ecosystem")

    c1, c2, c3 = st.columns(3, gap="large")

    with c1:
        st.markdown("""
        <div class="card">
            <h3>👤 Candidate Workspace</h3>
            <p>
            A complete candidate-side experience designed to simplify resume
            management, analysis, job discovery, and application tracking.
            </p>
            <ul>
                <li>Professional candidate profile</li>
                <li>Multiple resume management</li>
                <li>ATS score and resume feedback</li>
                <li>Skill and qualification extraction</li>
                <li>AI-powered job recommendations</li>
                <li>Job application tracking</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="card">
            <h3>🏢 HR Recruitment Workspace</h3>
            <p>
            An end-to-end hiring workspace for managing jobs, applicants,
            candidate rankings, interviews, decisions, and communication.
            </p>
            <ul>
                <li>Create and manage job posts</li>
                <li>Rank candidates automatically</li>
                <li>Track applicant status</li>
                <li>Schedule interviews</li>
                <li>Assign custom questions</li>
                <li>Send hiring and rejection emails</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="card">
            <h3>🛡 Administrative Control</h3>
            <p>
            Centralized platform governance for monitoring users, jobs,
            applications, interviews, analytics, and system activity.
            </p>
            <ul>
                <li>User and role management</li>
                <li>Job and application monitoring</li>
                <li>Interview record management</li>
                <li>Question bank control</li>
                <li>Live SQLite analytics</li>
                <li>System-wide statistics</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("## Explore Features by Role")

    candidate_tab, hr_tab, admin_tab = st.tabs([
        "👤 Candidate Experience",
        "🏢 HR Workspace",
        "🛡 Admin Control"
    ])

    with candidate_tab:
        st.markdown("""
        <div class="role-card">
            <h3>Candidate Experience</h3>
            <p>
            The candidate workflow supports the entire journey from building a
            strong professional profile to discovering relevant opportunities
            and tracking applications.
            </p>
            <ul>
                <li>Create and update a complete candidate profile</li>
                <li>Upload, store, delete, and manage multiple resumes</li>
                <li>Set a preferred default resume</li>
                <li>Extract skills, education, projects, experience, and certifications</li>
                <li>Calculate ATS compatibility and resume quality score</li>
                <li>Receive rule-based and Groq-powered AI feedback</li>
                <li>Discover newly posted HR jobs based on resume skills</li>
                <li>Apply using a new or saved resume</li>
                <li>Track application status and application history</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with hr_tab:
        st.markdown("""
        <div class="role-card">
            <h3>HR Recruitment Workspace</h3>
            <p>
            The HR workspace provides a complete recruitment pipeline for
            sourcing, evaluating, interviewing, and selecting candidates.
            </p>
            <ul>
                <li>Create, publish, edit, close, reopen, and delete job posts</li>
                <li>View all applicants for each active position</li>
                <li>Rank candidates using ATS, skill match, and overall score</li>
                <li>Move applicants through the recruitment pipeline</li>
                <li>Schedule interviews with date, time, mode, and meeting link</li>
                <li>Create and manage a reusable interview question bank</li>
                <li>Assign custom questions to individual candidates</li>
                <li>Send real interview, hiring, and rejection emails through SMTP</li>
                <li>Review job-level analytics and candidate performance</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with admin_tab:
        st.markdown("""
        <div class="role-card">
            <h3>Administrative Control Center</h3>
            <p>
            The administrative dashboard provides complete visibility and
            control across the recruitment platform.
            </p>
            <ul>
                <li>View and manage candidates, HR users, and administrators</li>
                <li>Monitor all jobs and applications across the system</li>
                <li>Manage interviews and question bank records</li>
                <li>Remove invalid or test records</li>
                <li>Track the recruitment funnel and application status distribution</li>
                <li>Analyze candidate scores, HR activity, and job performance</li>
                <li>Monitor real-time platform statistics from SQLite</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("## Intelligent Automation Layer")

    a1, a2, a3 = st.columns(3, gap="large")

    with a1:
        st.markdown("""
        <div class="feature-strip">
            <h3>📄 Resume Intelligence</h3>
            <p>
            Parses resumes, detects professional information, evaluates ATS
            compatibility, and provides actionable resume improvement feedback.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with a2:
        st.markdown("""
        <div class="feature-strip">
            <h3>🎯 Hybrid Matching</h3>
            <p>
            Combines TF-IDF, semantic similarity, skill matching, ATS
            compatibility, and recent HR job prioritization.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with a3:
        st.markdown("""
        <div class="feature-strip">
            <h3>🧠 Interview Automation</h3>
            <p>
            Generates interview questions, manages interview scheduling,
            records feedback, and automates candidate communication.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("## Live Platform Overview")

    m1, m2, m3, m4 = st.columns(4, gap="large")

    with m1:
        st.metric(
            "Total Users",
            count_all_users()
        )

    with m2:
        st.metric(
            "Total Jobs",
            count_jobs()
        )

    with m3:
        st.metric(
            "Applications",
            count_applications()
        )

    with m4:
        st.metric(
            "Interviews",
            count_interviews()
        )

    st.write("")

    st.markdown("""
    <div class="feature-strip">
        <h3>End-to-End AI Recruitment Platform</h3>
        <p>
        This project demonstrates a complete recruitment workflow covering
        resume intelligence, intelligent job matching, applicant tracking,
        interview management, real email communication, live analytics,
        and administrative oversight.
        </p>
    </div>
    """, unsafe_allow_html=True)

elif page == "👤 Candidate Profile":
    st.title("👤 Candidate Profile Management")

    if st.session_state.role not in ["Candidate", "Admin"]:
        st.error("Access denied. Only candidates can manage profiles.")
        st.stop()

    profile = get_candidate_profile(st.session_state.user_id)

    st.subheader("Profile Information")

    with st.form("candidate_profile_form"):
        phone = st.text_input("Phone", value=profile["phone"] if profile else "")
        location = st.text_input("Location", value=profile["location"] if profile else "")
        linkedin = st.text_input("LinkedIn", value=profile["linkedin"] if profile else "")
        github = st.text_input("GitHub", value=profile["github"] if profile else "")
        portfolio = st.text_input("Portfolio Website", value=profile["portfolio"] if profile else "")
        summary = st.text_area("Professional Summary", value=profile["summary"] if profile else "", height=120)
        skills = st.text_area("Skills", value=profile["skills"] if profile else "", placeholder="Python, SQL, Machine Learning")
        education = st.text_area("Education", value=profile["education"] if profile else "")
        experience = st.text_area("Experience", value=profile["experience"] if profile else "")

        submit_profile = st.form_submit_button("Save Profile")

        if submit_profile:
            save_or_update_candidate_profile(
                user_id=st.session_state.user_id,
                phone=phone,
                location=location,
                linkedin=linkedin,
                github=github,
                portfolio=portfolio,
                summary=summary,
                skills=skills,
                education=education,
                experience=experience
            )

            st.success("Profile saved successfully.")
            st.rerun()

    st.divider()

    st.subheader("Upload & Manage Resumes")

    uploaded_resume = st.file_uploader(
        "Upload Resume",
        type=["pdf", "docx", "txt"],
        key="profile_resume_upload"
    )

    make_default = st.checkbox("Set as default resume")

    if uploaded_resume and st.button("Save Resume"):
        resume_path = save_resume_permanently(
            uploaded_resume,
            st.session_state.user_id
        )

        save_candidate_resume(
            user_id=st.session_state.user_id,
            resume_name=uploaded_resume.name,
            resume_path=resume_path,
            is_default=1 if make_default else 0
        )

        st.success("Resume saved successfully.")
        st.rerun()

    st.divider()

    st.subheader("Saved Resumes")

    resumes = get_candidate_resumes(st.session_state.user_id)

    if resumes:
        resume_df = pd.DataFrame([
            {
                "Resume ID": resume["id"],
                "Resume Name": resume["resume_name"],
                "Default": "Yes" if resume["is_default"] else "No",
                "Uploaded At": resume["uploaded_at"]
            }
            for resume in resumes
        ])

        st.dataframe(resume_df, use_container_width=True)

        selected_resume_id = st.selectbox(
            "Select Resume ID",
            resume_df["Resume ID"].tolist()
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Set Selected as Default"):
                set_default_resume(
                    st.session_state.user_id,
                    selected_resume_id
                )
                st.success("Default resume updated.")
                st.rerun()

        with col2:
            if st.button("Delete Selected Resume"):
                delete_candidate_resume(
                    st.session_state.user_id,
                    selected_resume_id
                )
                st.success("Resume deleted.")
                st.rerun()
    else:
        st.info("No saved resumes yet.")

elif page == "📄 Resume Analysis":
    st.title("📄 Resume Analysis + AI Feedback")

    uploaded_file = st.file_uploader("Upload Resume", type=["pdf", "docx", "txt"])
    use_ai_feedback = st.toggle("Use Groq AI Feedback", value=False)

    if uploaded_file:
        file_path = save_uploaded_file(uploaded_file)

        with st.spinner("Parsing resume and extracting features..."):
            parsed_resume = parse_resume_metadata(file_path)
            rule_feedback = generate_resume_feedback(parsed_resume)
            ats_score = calculate_ats_score(parsed_resume)
            ats_details = ats_breakdown(parsed_resume)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Resume Score", f"{rule_feedback['resume_score']}/100")
        col2.metric("ATS Score", f"{ats_score}/100")
        col3.metric("Skills Found", len(parsed_resume.get("skills", [])))
        col4.metric("Word Count", parsed_resume.get("word_count", 0))

        st.progress(ats_score, text=f"ATS Compatibility: {ats_score}%")

        st.markdown("---")

        left, right = st.columns([1, 1])

        with left:
            st.subheader("Candidate Information")
            st.markdown(f"""
            <div class="card">
            <b>Name:</b> {parsed_resume.get("name", "")}<br>
            <b>Email:</b> {parsed_resume.get("email", "")}<br>
            <b>Phone:</b> {parsed_resume.get("phone", "")}<br>
            <b>LinkedIn:</b> {parsed_resume.get("linkedin", "")}<br>
            <b>GitHub:</b> {parsed_resume.get("github", "")}
            </div>
            """, unsafe_allow_html=True)

        with right:
            st.subheader("ATS Breakdown")
            st.json(ats_details)

        st.subheader("Extracted Skills")
        show_skill_badges(parsed_resume.get("skills", []))

        tab1, tab2, tab3, tab4 = st.tabs(["Strengths", "Weaknesses", "Suggestions", "AI Feedback"])

        with tab1:
            for item in rule_feedback["strengths"]:
                st.markdown(f"<div class='success-box'>✅ {item}</div><br>", unsafe_allow_html=True)

        with tab2:
            for item in rule_feedback["weaknesses"]:
                st.markdown(f"<div class='warning-box'>⚠️ {item}</div><br>", unsafe_allow_html=True)

        with tab3:
            for item in rule_feedback["suggestions"]:
                st.markdown(f"<div class='info-box'>💡 {item}</div><br>", unsafe_allow_html=True)

        with tab4:
            if use_ai_feedback:
                with st.spinner("Generating Groq AI feedback..."):
                    try:
                        ai_feedback = generate_ai_resume_feedback(parsed_resume)
                        st.markdown(ai_feedback)
                    except Exception as e:
                        st.error(f"AI feedback error: {e}")
            else:
                st.info("Enable Groq AI Feedback toggle to generate advanced AI feedback.")

        with st.expander("Resume Text Preview"):
            st.write(parsed_resume.get("raw_text", "")[:3000])

        permanent_resume_path = save_resume_permanently(
            uploaded_file,
            st.session_state.user_id
        )

        if st.button("Save Resume Analysis"):
            save_resume_history(
                user_id=st.session_state.user_id,
                resume_name=uploaded_file.name,
                resume_path=permanent_resume_path,
                ats_score=ats_score,
                detected_skills=json.dumps(parsed_resume.get("skills", [])),
                missing_skills=json.dumps(ats_details.get("missing_skills", [])),
                feedback=json.dumps(rule_feedback)
            )

            st.success("Resume analysis saved successfully.")

    st.divider()
    st.subheader("📚 Resume Analysis History")

    history = get_resume_history(st.session_state.user_id)

    if history:
        history_data = []

        for row in history:
            history_data.append({
                "Resume Name": row["resume_name"],
                "ATS Score": row["ats_score"],
                "Created At": row["created_at"]
            })

        st.dataframe(pd.DataFrame(history_data), use_container_width=True)

        with st.expander("View Detailed History"):
            for row in history:
                st.markdown(f"### {row['resume_name']}")
                st.write(f"**ATS Score:** {row['ats_score']}")
                st.write(f"**Created At:** {row['created_at']}")

                try:
                    skills = json.loads(row["detected_skills"])
                    st.write("**Detected Skills:**")
                    show_skill_badges(skills)
                except:
                    st.write("**Detected Skills:**", row["detected_skills"])

                try:
                    missing = json.loads(row["missing_skills"])
                    st.write("**Missing Skills:**")
                    show_skill_badges(missing)
                except:
                    st.write("**Missing Skills:**", row["missing_skills"])

                st.write("**Feedback:**")
                st.info(row["feedback"])

                st.divider()
    else:
        st.info("No resume analysis history found yet.")


elif page == "🎯 Job Recommendations":
    st.title("🎯 Hybrid Job Recommendations")

    uploaded_file = st.file_uploader(
        "Upload Resume",
        type=["pdf", "docx", "txt"],
        key="job_resume"
    )

    top_n = st.slider("Number of job recommendations", 5, 20, 10)

    if uploaded_file:
        file_path = save_uploaded_file(uploaded_file)
        parsed_resume = parse_resume_metadata(file_path)

        db_jobs = get_all_jobs_from_db()
        db_jobs = [
            job for job in db_jobs
            if "status" not in job.keys() or job["status"] == "Open"
        ]

        if len(db_jobs) > 0:
            jobs_df = pd.DataFrame([
                {
                    "title": job["title"],
                    "company": job["company"],
                    "description": job["description"],
                    "job_description": job["description"],
                    "skills": job["skills"],
                    "experience": job["experience"],
                    "salary": job["salary"],
                    "created_at": job["created_at"]
                }
                for job in db_jobs
            ])

            jobs_df["created_at"] = pd.to_datetime(
                jobs_df["created_at"],
                errors="coerce"
            )

            jobs_df = jobs_df.sort_values(
                by="created_at",
                ascending=False
            )

        else:
            st.warning("No HR-created jobs found yet. Using default dataset jobs.")
            jobs_df = pd.read_csv(PROJECT_ROOT / "data_cleaned" / "clean_jobs.csv")

        with st.spinner("Generating recommendations from latest HR-posted jobs..."):
            if len(db_jobs) > 0:
                resume_skills = set([
                    skill.lower().strip()
                    for skill in parsed_resume.get("skills", [])
                ])

                recommendation_rows = []

                for _, job in jobs_df.iterrows():
                    job_skills = set([
                        skill.lower().strip()
                        for skill in str(job.get("skills", "")).split(",")
                        if skill.strip()
                    ])

                    if job_skills:
                        matched_skills = resume_skills.intersection(job_skills)
                        skill_match_score = round((len(matched_skills) / len(job_skills)) * 100, 2)
                    else:
                        matched_skills = set()
                        skill_match_score = 0

                    ats_score = calculate_ats_score(parsed_resume)
                    hybrid_score = round((skill_match_score * 0.6) + (ats_score * 0.4), 2)

                    missing_skills = list(job_skills - resume_skills)

                    recommendation_rows.append({
                        "title": job.get("title", ""),
                        "company": job.get("company", ""),
                        "skills": job.get("skills", ""),
                        "experience": job.get("experience", ""),
                        "salary": job.get("salary", ""),
                        "job_description": job.get("job_description", ""),
                        "created_at": job.get("created_at", ""),
                        "matched_skills": list(matched_skills),
                        "missing_skills": missing_skills,
                        "semantic_score": skill_match_score,
                        "ats_score": ats_score,
                        "hybrid_score": hybrid_score
                    })

                recommendations = pd.DataFrame(recommendation_rows)

                recommendations["created_at"] = pd.to_datetime(
                    recommendations["created_at"],
                    errors="coerce"
                )

                recommendations = recommendations.sort_values(
                    by=["created_at", "hybrid_score"],
                    ascending=[False, False]
                ).head(top_n)

            else:
                recommendations = recommend_jobs(
                    parsed_resume=parsed_resume,
                    jobs_df=jobs_df,
                    top_n=top_n,
                    method="hybrid"
                )

        if len(db_jobs) == 0 and "created_at" in recommendations.columns:
            recommendations["created_at"] = pd.to_datetime(
                recommendations["created_at"],
                errors="coerce"
            )

            recommendations = recommendations.sort_values(
                by=["created_at", "hybrid_score"],
                ascending=[False, False]
            ).head(top_n)

        st.subheader("Recommended Jobs")
        st.dataframe(recommendations, use_container_width=True)

        if st.button("Save Job Recommendations"):
            save_job_recommendation_history(
                user_id=st.session_state.user_id,
                resume_name=uploaded_file.name,
                top_n=top_n,
                method="hybrid",
                recommendations=recommendations
            )

            st.success("Job recommendations saved successfully.")

        if "missing_skills" in recommendations.columns:
            st.subheader("Learning Path for Top Job")

            top_missing = recommendations.iloc[0].get("missing_skills", [])
            learning_path = generate_learning_path(top_missing)

            for item in learning_path:
                st.markdown(
                    f"""
                    <div class='info-box'>
                        <b>{item['skill']}</b><br>
                        {item['recommendation']}
                    </div><br>
                    """,
                    unsafe_allow_html=True
                )

        csv = recommendations.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Recommendations CSV",
            csv,
            "recommended_jobs.csv",
            "text/csv"
        )

    st.divider()
    st.subheader("📚 Job Recommendation History")

    recommendation_history = get_job_recommendation_history(
        st.session_state.user_id
    )

    if recommendation_history:
        history_table = []

        for row in recommendation_history:
            history_table.append({
                "History ID": row["id"],
                "Resume Name": row["resume_name"],
                "Top N": row["top_n"],
                "Method": row["method"],
                "Created At": row["created_at"]
            })

        st.dataframe(pd.DataFrame(history_table), use_container_width=True)

        selected_history_id = st.selectbox(
            "Select history record to view recommended jobs",
            [row["id"] for row in recommendation_history],
            format_func=lambda x: f"History ID: {x}"
        )

        selected_jobs = get_recommended_jobs_by_history(selected_history_id)

        if selected_jobs:
            jobs_table = []

            for job in selected_jobs:
                jobs_table.append({
                    "Job Title": job["job_title"],
                    "Company": job["company"],
                    "Similarity Score": job["similarity_score"],
                    "ATS Score": job["ats_score"],
                    "Hybrid Score": job["hybrid_score"],
                    "Missing Skills": job["missing_skills"]
                })

            selected_jobs_df = pd.DataFrame(jobs_table)

            st.subheader("Saved Recommended Jobs")
            st.dataframe(selected_jobs_df, use_container_width=True)

            csv_history = selected_jobs_df.to_csv(index=False).encode("utf-8")

            st.download_button(
                "Download Saved Recommendation History",
                csv_history,
                f"recommendation_history_{selected_history_id}.csv",
                "text/csv"
            )

            with st.expander("View Job Descriptions"):
                for job in selected_jobs:
                    st.markdown(f"### {job['job_title']}")
                    st.write(f"**Company:** {job['company']}")
                    st.write(f"**Hybrid Score:** {job['hybrid_score']}")
                    st.write("**Job Description:**")
                    st.info(job["job_description"])
                    st.divider()
        else:
            st.info("No jobs found for this history record.")
    else:
        st.info("No job recommendation history found yet.")

elif page == "📝 Apply to Jobs":
    st.title("📝 Apply to Jobs")

    if st.session_state.role not in ["Candidate", "Admin"]:
        st.error("Access denied. Only candidates can apply to jobs.")
        st.stop()

    jobs = get_all_jobs_from_db()

    if not jobs:
        st.info("No jobs available yet.")
    else:
        jobs_options = {
            f"{job['id']} - {job['title']} at {job['company']}": job
            for job in jobs
        }

        selected_label = st.selectbox(
            "Select Job",
            list(jobs_options.keys())
        )

        selected_job = jobs_options[selected_label]

        st.subheader("Job Details")
        st.markdown(f"""
        <div class="card">
            <b>Title:</b> {selected_job['title']}<br>
            <b>Company:</b> {selected_job['company']}<br>
            <b>Skills:</b> {selected_job['skills']}<br>
            <b>Experience:</b> {selected_job['experience']}<br>
            <b>Salary:</b> {selected_job['salary']}<br><br>
            <b>Description:</b><br>{selected_job['description']}
        </div>
        """, unsafe_allow_html=True)

        default_resume = get_default_resume(st.session_state.user_id)

        use_default_resume = False

        if default_resume:
            use_default_resume = st.checkbox(
                f"Use default resume: {default_resume['resume_name']}"
            )

        uploaded_resume = st.file_uploader(
            "Upload Resume to Apply",
            type=["pdf", "docx", "txt"],
            key="apply_resume"
        )

        if uploaded_resume or use_default_resume:
            if use_default_resume:
                file_path = default_resume["resume_path"]
                permanent_resume_path = default_resume["resume_path"]
                resume_name_for_application = default_resume["resume_name"]
            else:
                file_path = save_uploaded_file(uploaded_resume)

                permanent_resume_path = save_resume_permanently(
                    uploaded_resume,
                    st.session_state.user_id
                )

                resume_name_for_application = uploaded_resume.name

            with st.spinner("Analyzing resume for this job..."):
                parsed_resume = parse_resume_metadata(file_path)
                ats_score = calculate_ats_score(parsed_resume)

                resume_skills = set([
                    skill.lower().strip()
                    for skill in parsed_resume.get("skills", [])
                ])

                job_skills = set([
                    skill.lower().strip()
                    for skill in str(selected_job["skills"]).split(",")
                    if skill.strip()
                ])

                if job_skills:
                    matched_skills = resume_skills.intersection(job_skills)
                    semantic_score = round((len(matched_skills) / len(job_skills)) * 100, 2)
                else:
                    semantic_score = 0

                overall_score = round((ats_score * 0.5) + (semantic_score * 0.5), 2)

            col1, col2, col3 = st.columns(3)

            col1.metric("ATS Score", f"{ats_score}/100")
            col2.metric("Skill Match", f"{semantic_score}/100")
            col3.metric("Overall Score", f"{overall_score}/100")

            if st.button("Apply Now", use_container_width=True):
                apply_to_job(
                    candidate_id=st.session_state.user_id,
                    job_id=selected_job["id"],
                    resume_name=resume_name_for_application,
                    resume_path=permanent_resume_path,
                    ats_score=ats_score,
                    semantic_score=semantic_score,
                    overall_score=overall_score
                )

                st.success("Application submitted successfully.")

    st.divider()
    st.subheader("📚 My Applications")

    applications = get_candidate_applications(st.session_state.user_id)

    if applications:
        apps_data = []

        for app in applications:
            apps_data.append({
                "Application ID": app["id"],
                "Job Title": app["job_title"],
                "Company": app["company"],
                "ATS Score": app["ats_score"],
                "Skill Match": app["semantic_score"],
                "Overall Score": app["overall_score"],
                "Status": app["status"],
                "Applied At": app["applied_at"]
            })

        st.dataframe(pd.DataFrame(apps_data), use_container_width=True)
    else:
        st.info("You have not applied to any jobs yet.")

elif page == "🏢 HR Job Posting":
    st.title("🏢 HR Job Posting")

    if st.session_state.role not in ["HR", "Admin"]:
        st.error("Access denied. Only HR and Admin can create job posts.")
        st.stop()

    st.subheader("Create New Job Post")

    with st.form("create_job_form"):
        title = st.text_input("Job Title")
        company = st.text_input("Company Name")
        skills = st.text_area("Required Skills", placeholder="Python, SQL, Machine Learning, NLP, etc.")
        experience = st.text_input("Experience Required", placeholder="0-8 years")
        salary = st.text_input("Salary Range", placeholder="PKR 60,000 - 450,000")
        description = st.text_area("Job Description", height=200)

        submit_job = st.form_submit_button("Create Job Post")

        if submit_job:
            if not title or not company or not description:
                st.error("Job title, company, and description are required.")
            else:
                create_job(
                    title=title,
                    company=company,
                    description=description,
                    skills=skills,
                    experience=experience,
                    salary=salary,
                    created_by=st.session_state.user_id
                )

                st.success("Job post created successfully.")

    st.divider()

    st.subheader("Your Posted Jobs")

    if st.session_state.role == "Admin":
        jobs = get_all_jobs_from_db()
    else:
        jobs = get_hr_jobs(st.session_state.user_id)

    if jobs:
        jobs_data = []

        for job in jobs:
            jobs_data.append({
                "ID": job["id"],
                "Title": job["title"],
                "Company": job["company"],
                "Skills": job["skills"],
                "Experience": job["experience"],
                "Salary": job["salary"],
                "Created At": job["created_at"]
            })

        st.dataframe(pd.DataFrame(jobs_data), use_container_width=True)

        with st.expander("View Full Job Descriptions"):
            for job in jobs:
                st.markdown(f"### {job['title']}")
                st.write(f"**Company:** {job['company']}")
                st.write(f"**Skills:** {job['skills']}")
                st.write(f"**Experience:** {job['experience']}")
                st.write(f"**Salary:** {job['salary']}")
                st.write("**Description:**")
                st.info(job["description"])
                st.divider()
    else:
        st.info("No job posts created yet.")

elif page == "🛠 HR Job Management":
    st.title("🛠 HR Job Management")

    if st.session_state.role not in ["HR", "Admin"]:
        st.error("Access denied. Only HR/Admin can manage jobs.")
        st.stop()

    if st.session_state.role == "Admin":
        jobs = get_all_jobs_from_db()
    else:
        jobs = get_hr_jobs(st.session_state.user_id)

    if not jobs:
        st.info("No jobs found. Create a job first from HR Job Posting.")
    else:
        job_options = {
            f"{job['id']} - {job['title']} at {job['company']}": job
            for job in jobs
        }

        selected_job_label = st.selectbox(
            "Select Job to Manage",
            list(job_options.keys())
        )

        selected_job = job_options[selected_job_label]
        selected_job_id = selected_job["id"]

        tab1, tab2, tab3 = st.tabs([
            "Edit Job",
            "Applicants",
            "Job Analytics"
        ])

        with tab1:
            st.subheader("Edit Job Details")

            with st.form("edit_job_form"):
                title = st.text_input("Job Title", value=selected_job["title"])
                company = st.text_input("Company", value=selected_job["company"])
                skills = st.text_area("Skills", value=selected_job["skills"] or "")
                experience = st.text_input("Experience", value=selected_job["experience"] or "")
                salary = st.text_input("Salary", value=selected_job["salary"] or "")
                description = st.text_area("Description", value=selected_job["description"] or "", height=180)

                current_status = selected_job["status"] if "status" in selected_job.keys() and selected_job["status"] else "Open"

                status = st.selectbox(
                    "Job Status",
                    ["Open", "Closed"],
                    index=0 if current_status == "Open" else 1
                )

                update_btn = st.form_submit_button("Update Job")

                if update_btn:
                    update_job(
                        job_id=selected_job_id,
                        title=title,
                        company=company,
                        description=description,
                        skills=skills,
                        experience=experience,
                        salary=salary,
                        status=status
                    )

                    st.success("Job updated successfully.")
                    st.rerun()

            st.warning("Delete job carefully. It may affect related applications.")

            if st.button("Delete This Job"):
                delete_job(selected_job_id)
                st.success("Job deleted successfully.")
                st.rerun()

        with tab2:
            st.subheader("Applicants for This Job")

            applicants = get_applicants_by_job(selected_job_id)

            if applicants:
                applicants_df = pd.DataFrame([
                    {
                        "Application ID": app["id"],
                        "Candidate": app["candidate_name"],
                        "Email": app["candidate_email"],
                        "ATS Score": app["ats_score"],
                        "Skill Match": app["semantic_score"],
                        "Overall Score": app["overall_score"],
                        "Status": app["status"],
                        "Applied At": app["applied_at"]
                    }
                    for app in applicants
                ])

                st.dataframe(applicants_df, use_container_width=True)

                selected_app_id = st.selectbox(
                    "Select Application ID",
                    applicants_df["Application ID"].tolist(),
                    key="job_mgmt_app_id"
                )

                new_status = st.selectbox(
                    "Update Applicant Status",
                    ["Applied", "Shortlisted", "Interview", "Rejected", "Hired"],
                    key="job_mgmt_status"
                )

                if st.button("Update Applicant Status"):
                    update_application_status(selected_app_id, new_status)
                    st.success("Applicant status updated.")
                    st.rerun()

                csv = applicants_df.to_csv(index=False).encode("utf-8")

                st.download_button(
                    "Download Applicants CSV",
                    csv,
                    f"applicants_job_{selected_job_id}.csv",
                    "text/csv"
                )
            else:
                st.info("No applicants for this job yet.")

        with tab3:
            st.subheader("Job-Specific Analytics")

            total_applicants = count_applicants_by_job(selected_job_id)
            score_summary = get_job_score_summary(selected_job_id)

            c1, c2, c3, c4 = st.columns(4)

            c1.metric("Total Applicants", total_applicants)
            c2.metric(
                "Avg ATS",
                round(score_summary["avg_ats"], 2) if score_summary and score_summary["avg_ats"] else 0
            )
            c3.metric(
                "Avg Skill Match",
                round(score_summary["avg_semantic"], 2) if score_summary and score_summary["avg_semantic"] else 0
            )
            c4.metric(
                "Avg Overall",
                round(score_summary["avg_overall"], 2) if score_summary and score_summary["avg_overall"] else 0
            )

            applicants = get_applicants_by_job(selected_job_id)

            if applicants:
                analytics_df = pd.DataFrame([
                    {
                        "Candidate": app["candidate_name"],
                        "ATS Score": app["ats_score"],
                        "Skill Match": app["semantic_score"],
                        "Overall Score": app["overall_score"],
                        "Status": app["status"]
                    }
                    for app in applicants
                ])

                st.dataframe(analytics_df, use_container_width=True)

                fig = px.bar(
                    analytics_df,
                    x="Candidate",
                    y="Overall Score",
                    title="Candidate Scores for Selected Job"
                )
                st.plotly_chart(fig, use_container_width=True)

                status_df = analytics_df["Status"].value_counts().reset_index()
                status_df.columns = ["Status", "Count"]

                fig2 = px.pie(
                    status_df,
                    names="Status",
                    values="Count",
                    title="Applicant Status Distribution"
                )
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("No analytics available until candidates apply.")

elif page == "❓ Interview Questions":
    st.title("❓ AI Interview Question Generator")

    uploaded_file = st.file_uploader("Upload Resume", type=["pdf", "docx", "txt"], key="interview_resume")

    job_description = st.text_area(
        "Paste Job Description",
        height=180,
        placeholder="Example: We need a Data Scientist with Python, SQL, Machine Learning, TensorFlow, Docker, AWS..."
    )

    difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard"])
    use_ai_interview = st.toggle("Use Groq AI Interview Generator", value=True)

    if uploaded_file and st.button("Generate Interview Questions"):
        file_path = save_uploaded_file(uploaded_file)
        parsed_resume = parse_resume_metadata(file_path)

        if use_ai_interview:
            with st.spinner("Generating AI interview questions..."):
                try:
                    ai_questions = generate_ai_interview_questions(
                        parsed_resume=parsed_resume,
                        job_description=job_description,
                        difficulty=difficulty
                    )
                    st.markdown(ai_questions)
                except Exception as e:
                    st.error(f"AI interview error: {e}")
        else:
            result = create_interview_pipeline(
                resume_path=file_path,
                job_description=job_description,
                difficulty=difficulty
            )

            st.subheader("Candidate")
            st.write(result["candidate_name"])
            st.write(result["candidate_email"])

            st.subheader("Missing Skills")
            show_skill_badges(result["missing_skills"])

            if result["missing_skills"]:
                st.subheader("Learning Path")
                learning_path = generate_learning_path(result["missing_skills"])
                for item in learning_path:
                    st.markdown(f"<div class='info-box'><b>{item['skill']}</b><br>{item['recommendation']}</div><br>", unsafe_allow_html=True)

            st.subheader("Technical Questions")
            for q in result["questions"]["technical_questions"]:
                st.write("- " + q)

            st.subheader("Behavioral Questions")
            for q in result["questions"]["behavioral_questions"]:
                st.write("- " + q)

            st.subheader("Gap-Based Questions")
            for q in result["questions"]["gap_based_questions"]:
                st.write("- " + q)


elif page == "👥 Candidate Ranking":
    st.title("👥 Candidate Ranking")

    if st.session_state.role not in ["HR", "Admin"]:
        st.error("Access denied. Only HR and Admin can view candidate ranking.")
        st.stop()

    if st.session_state.role == "Admin":
        applications = get_all_applications()
    else:
        applications = get_applications_for_hr(st.session_state.user_id)

    if applications:
        ranking_data = []

        for app in applications:
            ranking_data.append({
                "Application ID": app["id"],
                "Candidate": app["candidate_name"],
                "Email": app["candidate_email"],
                "Job Title": app["job_title"],
                "Company": app["company"],
                "ATS Score": app["ats_score"],
                "Skill Match": app["semantic_score"],
                "Overall Score": app["overall_score"],
                "Status": app["status"],
                "Applied At": app["applied_at"]
            })

        ranking_df = pd.DataFrame(ranking_data)
        ranking_df = ranking_df.sort_values(by="Overall Score", ascending=False)

        st.dataframe(ranking_df, use_container_width=True)

        st.divider()
        st.subheader("Update Application Status")

        selected_app_id = st.selectbox(
            "Select Application ID",
            ranking_df["Application ID"].tolist()
        )

        new_status = st.selectbox(
            "Select New Status",
            ["Applied", "Shortlisted", "Interview", "Rejected", "Hired"]
        )

        if st.button("Update Status"):
            update_application_status(selected_app_id, new_status)
            st.success("Application status updated successfully.")
            st.rerun()

        csv = ranking_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Candidate Ranking CSV",
            csv,
            "candidate_ranking.csv",
            "text/csv"
        )

    else:
        st.info("No candidate applications found yet.")

elif page == "🗓 Interview Management":
    st.title("🗓 Interview Scheduling + Feedback")

    if st.session_state.role not in ["HR", "Admin"]:
        st.error("Access denied. Only HR/Admin can manage interviews.")
        st.stop()

    applications = get_all_applications() if st.session_state.role == "Admin" else get_applications_for_hr(st.session_state.user_id)

    if not applications:
        st.info("No applications found.")
    else:
        app_options = {
            f"{app['id']} - {app['candidate_name']} | {app['job_title']} | Score: {app['overall_score']}": app
            for app in applications
        }

        selected_app_label = st.selectbox("Select Candidate Application", list(app_options.keys()))
        selected_app = app_options[selected_app_label]

        st.subheader("Candidate/Application Details")
        st.write(f"**Candidate:** {selected_app['candidate_name']}")
        st.write(f"**Email:** {selected_app['candidate_email']}")
        st.write(f"**Job:** {selected_app['job_title']}")
        st.write(f"**Company:** {selected_app['company']}")
        st.write(f"**Overall Score:** {selected_app['overall_score']}")
        st.write(f"**Current Status:** {selected_app['status']}")

        st.divider()
        st.subheader("Schedule Interview")

        interview_date = st.date_input("Interview Date")
        interview_time = st.time_input("Interview Time")
        interview_mode = st.selectbox("Interview Mode", ["Online", "On-site", "Phone Call"])
        meeting_link = st.text_input("Meeting Link / Office Location")

        interview_email = generate_candidate_email(
            candidate_name=selected_app["candidate_name"],
            job_title=selected_app["job_title"],
            company=selected_app["company"],
            decision="Interview",
            interview_date=str(interview_date),
            interview_time=str(interview_time),
            interview_mode=interview_mode,
            meeting_link=meeting_link
        )

        with st.expander("Preview Interview Email"):
            st.text_area("Email Message", interview_email, height=300)

        if st.button("Schedule Interview"):

            schedule_interview(
                application_id=selected_app["id"],
                interview_date=str(interview_date),
                interview_time=str(interview_time),
                interview_mode=interview_mode,
                meeting_link=meeting_link,
                email_message=interview_email
            )

            subject = extract_email_subject(interview_email)
            body = clean_email_body(interview_email)

            email_success, email_message = send_email(
                to_email=selected_app["candidate_email"],
                subject=subject,
                body=body
            )

            if email_success:
                st.success("Interview scheduled and email sent to candidate.")
            else:
                st.warning("Interview scheduled, but email was not sent.")
                st.error(email_message)
            
            st.rerun()

    st.divider()
    st.subheader("Interview Records")

    interviews = get_all_interviews() if st.session_state.role == "Admin" else get_interviews_for_hr(st.session_state.user_id)

    if interviews:
        interview_df = pd.DataFrame([
            {
                "Interview ID": row["id"],
                "Candidate": row["candidate_name"],
                "Email": row["candidate_email"],
                "Job": row["job_title"],
                "Company": row["company"],
                "Date": row["interview_date"],
                "Time": row["interview_time"],
                "Mode": row["interview_mode"],
                "Decision": row["decision"],
                "Status": row["status"]
            }
            for row in interviews
        ])

        st.dataframe(interview_df, use_container_width=True)

        selected_interview_id = st.selectbox(
            "Select Interview ID for Feedback",
            interview_df["Interview ID"].tolist()
        )

        feedback = st.text_area("Interview Feedback", height=150)
        decision = st.selectbox("Final Decision", ["Pending", "Hired", "Rejected"])

        rejection_reason = ""
        if decision == "Rejected":
            rejection_reason = st.text_area(
                "Rejection Reason",
                placeholder="Example: Candidate has strong basics but lacks required hands-on experience in SQL and ML deployment."
            )

        selected_interview = next(row for row in interviews if row["id"] == selected_interview_id)

        final_email = generate_candidate_email(
            candidate_name=selected_interview["candidate_name"],
            job_title=selected_interview["job_title"],
            company=selected_interview["company"],
            decision=decision,
            reason=rejection_reason
        )

        with st.expander("Preview Final Decision Email"):
            st.text_area("Final Email", final_email, height=300)

        if st.button("Save Interview Feedback / Decision"):
            update_interview_feedback(
                interview_id=selected_interview_id,
                feedback=feedback,
                decision=decision
            )

            if decision in ["Hired", "Rejected"]:
                subject = extract_email_subject(final_email)
                body = clean_email_body(final_email)

                email_success, email_message = send_email(
                    to_email=selected_interview["candidate_email"],
                    subject=subject,
                    body=body
                )

                if email_success:
                    st.success(f"Decision saved and {decision.lower()} email sent to candidate.")
                else:
                    st.warning("Decision saved, but email was not sent.")
                    st.error(email_message)
            else:
                st.success("Interview feedback saved.")

            st.rerun()

    else:
        st.info("No interview records found.")

elif page == "🧠 Question Bank":
    st.title("🧠 Custom Interview Question Bank")

    if st.session_state.role not in ["HR", "Admin"]:
        st.error("Access denied. Only HR/Admin can manage question bank.")
        st.stop()

    st.subheader("Add Custom Question")

    with st.form("question_form"):
        question = st.text_area("Question")
        category = st.selectbox(
            "Category",
            ["Technical", "Behavioral", "Project-Based", "Gap-Based", "HR", "Scenario-Based"]
        )
        difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])

        submit_question = st.form_submit_button("Add Question")

        if submit_question:
            if not question:
                st.error("Question cannot be empty.")
            else:
                create_question(
                    question=question,
                    category=category,
                    difficulty=difficulty,
                    created_by=st.session_state.user_id
                )
                st.success("Question added successfully.")

    st.divider()
    st.subheader("Question Bank")

    questions = get_question_bank()

    if questions:
        q_df = pd.DataFrame([
            {
                "Question ID": q["id"],
                "Question": q["question"],
                "Category": q["category"],
                "Difficulty": q["difficulty"],
                "Created At": q["created_at"]
            }
            for q in questions
        ])

        st.dataframe(q_df, use_container_width=True)
    else:
        st.info("No custom questions added yet.")

    st.divider()
    st.subheader("Assign Questions to Candidate")

    applications = get_all_applications() if st.session_state.role == "Admin" else get_applications_for_hr(st.session_state.user_id)

    if applications and questions:
        app_options = {
            f"{app['id']} - {app['candidate_name']} | {app['job_title']}": app
            for app in applications
        }

        selected_app_label = st.selectbox("Select Candidate Application", list(app_options.keys()))
        selected_app = app_options[selected_app_label]

        question_options = {
            f"{q['id']} - {q['category']} - {q['difficulty']}": q
            for q in questions
        }

        selected_question_labels = st.multiselect(
            "Select Questions",
            list(question_options.keys())
        )

        if st.button("Assign Selected Questions"):
            for label in selected_question_labels:
                assign_question_to_application(
                    application_id=selected_app["id"],
                    question_id=question_options[label]["id"]
                )

            st.success("Questions assigned successfully.")

        assigned = get_assigned_questions(selected_app["id"])

        st.subheader("Assigned Questions for Selected Candidate")

        if assigned:
            for q in assigned:
                st.markdown(f"""
                <div class="card">
                    <b>{q['category']} | {q['difficulty']}</b><br><br>
                    {q['question']}
                </div><br>
                """, unsafe_allow_html=True)
        else:
            st.info("No questions assigned to this candidate yet.")
    else:
        st.info("Applications and questions are required before assignment.")

elif page == "📊 Analytics Dashboard":
    st.title("📊 Live Analytics Dashboard")

    st.caption("Real-time recruitment analytics powered by SQLite database.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Users", count_all_users())
    col2.metric("Total Jobs", count_jobs())
    col3.metric("Applications", count_applications())
    col4.metric("Interviews", count_interviews())

    col5, col6, col7, col8 = st.columns(4)

    col5.metric("Candidates", count_users_by_role("Candidate"))
    col6.metric("HR Users", count_users_by_role("HR"))
    col7.metric("Question Bank", count_questions())
    col8.metric("Hired", count_applications_by_status("Hired"))

    st.divider()

    st.subheader("Hiring Funnel")

    funnel_data = pd.DataFrame([
        {"Status": "Applied", "Count": count_applications_by_status("Applied")},
        {"Status": "Shortlisted", "Count": count_applications_by_status("Shortlisted")},
        {"Status": "Interview", "Count": count_applications_by_status("Interview")},
        {"Status": "Hired", "Count": count_applications_by_status("Hired")},
        {"Status": "Rejected", "Count": count_applications_by_status("Rejected")}
    ])

    st.dataframe(funnel_data, use_container_width=True)

    if not funnel_data.empty:
        fig = px.bar(
            funnel_data,
            x="Status",
            y="Count",
            title="Recruitment Funnel"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Application Status Distribution")

        status_rows = get_application_status_summary()

        if status_rows:
            status_df = pd.DataFrame([
                {
                    "Status": row["status"],
                    "Total": row["total"]
                }
                for row in status_rows
            ])

            fig = px.pie(
                status_df,
                names="Status",
                values="Total",
                title="Application Status Distribution"
            )

            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(status_df, use_container_width=True)
        else:
            st.info("No application status data available.")

    with right:
        st.subheader("Interview Decision Distribution")

        decision_rows = get_interview_decision_summary()

        if decision_rows:
            decision_df = pd.DataFrame([
                {
                    "Decision": row["decision"],
                    "Total": row["total"]
                }
                for row in decision_rows
            ])

            fig = px.pie(
                decision_df,
                names="Decision",
                values="Total",
                title="Interview Decisions"
            )

            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(decision_df, use_container_width=True)
        else:
            st.info("No interview decision data available.")

    st.divider()

    st.subheader("Job-wise Applications")

    job_rows = get_job_application_summary()

    if job_rows:
        job_df = pd.DataFrame([
            {
                "Job Title": row["job_title"],
                "Company": row["company"],
                "Total Applications": row["total_applications"],
                "Average Score": round(row["avg_score"], 2) if row["avg_score"] else 0
            }
            for row in job_rows
        ])

        st.dataframe(job_df, use_container_width=True)

        fig = px.bar(
            job_df,
            x="Job Title",
            y="Total Applications",
            title="Applications per Job"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No job analytics available.")

    st.divider()

    st.subheader("Candidate Score Distribution")

    score_rows = get_score_distribution()

    if score_rows:
        score_df = pd.DataFrame([
            {
                "ATS Score": row["ats_score"],
                "Skill Match": row["semantic_score"],
                "Overall Score": row["overall_score"],
                "Status": row["status"]
            }
            for row in score_rows
        ])

        st.dataframe(score_df, use_container_width=True)

        fig = px.histogram(
            score_df,
            x="Overall Score",
            nbins=10,
            title="Overall Score Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        fig2 = px.scatter(
            score_df,
            x="ATS Score",
            y="Skill Match",
            color="Status",
            title="ATS Score vs Skill Match"
        )

        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No score data available.")

    st.divider()

    st.subheader("HR Activity Summary")

    hr_rows = get_hr_activity_summary()

    if hr_rows:
        hr_df = pd.DataFrame([
            {
                "HR Name": row["hr_name"],
                "HR Email": row["hr_email"],
                "Posted Jobs": row["total_jobs"],
                "Received Applications": row["total_applications"]
            }
            for row in hr_rows
        ])

        st.dataframe(hr_df, use_container_width=True)

        fig = px.bar(
            hr_df,
            x="HR Name",
            y="Posted Jobs",
            title="Jobs Posted by HR"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No HR activity data available.")

    st.divider()

    st.subheader("Recent Applications")

    recent_rows = get_recent_applications()

    if recent_rows:
        recent_df = pd.DataFrame([
            {
                "Application ID": row["id"],
                "Candidate": row["candidate_name"],
                "Job": row["job_title"],
                "Company": row["company"],
                "Overall Score": row["overall_score"],
                "Status": row["status"],
                "Applied At": row["applied_at"]
            }
            for row in recent_rows
        ])

        st.dataframe(recent_df, use_container_width=True)
    else:
        st.info("No recent applications found.")

elif page == "🛡 Admin Management":
    st.title("🛡 Admin Management Panel")

    if st.session_state.role != "Admin":
        st.error("Access denied. Admin only.")
        st.stop()

    st.caption("Manage users, jobs, applications, interviews, and question bank records.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Users", count_all_users())
    col2.metric("Candidates", count_users_by_role("Candidate"))
    col3.metric("HR Users", count_users_by_role("HR"))
    col4.metric("Applications", count_applications())

    st.divider()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Users",
        "Jobs",
        "Applications",
        "Interviews",
        "Question Bank"
    ])

    with tab1:
        st.subheader("Manage Users")

        users = get_all_users()

        if users:
            users_df = pd.DataFrame([
                {
                    "User ID": user["id"],
                    "Full Name": user["full_name"],
                    "Email": user["email"],
                    "Role": user["role"],
                    "Created At": user["created_at"]
                }
                for user in users
            ])

            st.dataframe(users_df, use_container_width=True)

            user_id = st.selectbox(
                "Select User ID to Delete",
                users_df["User ID"].tolist(),
                key="delete_user_id"
            )

            st.warning("Deleting a user can affect related jobs/applications.")

            if st.button("Delete Selected User"):
                if user_id == st.session_state.user_id:
                    st.error("You cannot delete your own admin account while logged in.")
                else:
                    delete_user(user_id)
                    st.success("User deleted successfully.")
                    st.rerun()
        else:
            st.info("No users found.")

    with tab2:
        st.subheader("Manage Jobs")

        jobs = get_all_jobs_admin()

        if jobs:
            jobs_df = pd.DataFrame([
                {
                    "Job ID": job["id"],
                    "Title": job["title"],
                    "Company": job["company"],
                    "HR Name": job["hr_name"],
                    "HR Email": job["hr_email"],
                    "Skills": job["skills"],
                    "Experience": job["experience"],
                    "Salary": job["salary"],
                    "Created At": job["created_at"]
                }
                for job in jobs
            ])

            st.dataframe(jobs_df, use_container_width=True)

            job_id = st.selectbox(
                "Select Job ID to Delete",
                jobs_df["Job ID"].tolist(),
                key="delete_job_id"
            )

            if st.button("Delete Selected Job"):
                delete_job(job_id)
                st.success("Job deleted successfully.")
                st.rerun()
        else:
            st.info("No jobs found.")

    with tab3:
        st.subheader("Manage Applications")

        applications = get_all_applications()

        if applications:
            apps_df = pd.DataFrame([
                {
                    "Application ID": app["id"],
                    "Candidate": app["candidate_name"],
                    "Email": app["candidate_email"],
                    "Job": app["job_title"],
                    "Company": app["company"],
                    "ATS Score": app["ats_score"],
                    "Skill Match": app["semantic_score"],
                    "Overall Score": app["overall_score"],
                    "Status": app["status"],
                    "Applied At": app["applied_at"]
                }
                for app in applications
            ])

            st.dataframe(apps_df, use_container_width=True)

            application_id = st.selectbox(
                "Select Application ID to Delete",
                apps_df["Application ID"].tolist(),
                key="delete_application_id"
            )

            if st.button("Delete Selected Application"):
                delete_application(application_id)
                st.success("Application deleted successfully.")
                st.rerun()
        else:
            st.info("No applications found.")

    with tab4:
        st.subheader("Manage Interviews")

        interviews = get_all_interviews()

        if interviews:
            interviews_df = pd.DataFrame([
                {
                    "Interview ID": interview["id"],
                    "Candidate": interview["candidate_name"],
                    "Email": interview["candidate_email"],
                    "Job": interview["job_title"],
                    "Company": interview["company"],
                    "Date": interview["interview_date"],
                    "Time": interview["interview_time"],
                    "Mode": interview["interview_mode"],
                    "Decision": interview["decision"],
                    "Created At": interview["created_at"]
                }
                for interview in interviews
            ])

            st.dataframe(interviews_df, use_container_width=True)

            interview_id = st.selectbox(
                "Select Interview ID to Delete",
                interviews_df["Interview ID"].tolist(),
                key="delete_interview_id"
            )

            if st.button("Delete Selected Interview"):
                delete_interview(interview_id)
                st.success("Interview deleted successfully.")
                st.rerun()
        else:
            st.info("No interviews found.")

    with tab5:
        st.subheader("Manage Question Bank")

        questions = get_all_questions_admin()

        if questions:
            questions_df = pd.DataFrame([
                {
                    "Question ID": question["id"],
                    "Question": question["question"],
                    "Category": question["category"],
                    "Difficulty": question["difficulty"],
                    "Created By": question["created_by_name"],
                    "Created At": question["created_at"]
                }
                for question in questions
            ])

            st.dataframe(questions_df, use_container_width=True)

            question_id = st.selectbox(
                "Select Question ID to Delete",
                questions_df["Question ID"].tolist(),
                key="delete_question_id"
            )

            if st.button("Delete Selected Question"):
                delete_question(question_id)
                st.success("Question deleted successfully.")
                st.rerun()
        else:
            st.info("No questions found.")

elif page == "ℹ About":
    st.title("ℹ About Project")

    st.markdown("""
    <div class="hero">
    <h2>AI Resume Analyzer + Interview Pipeline</h2>
    <p>
    A full-stack AI recruitment platform built with Python, NLP, machine learning,
    semantic embeddings, Groq LLM API, and Streamlit.
    </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    ### Tech Stack
    - Python
    - Pandas
    - Scikit-learn
    - Sentence Transformers
    - Streamlit
    - PyMuPDF
    - python-docx
    - Groq LLM API
    """)