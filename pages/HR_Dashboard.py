import streamlit as st
from utils.session import require_role, logout_session

st.set_page_config(
    page_title="HR Dashboard | Smart AI",
    page_icon="🏢",
    layout="wide"
)

require_role(["HR"])

st.title("🏢 HR Dashboard")
st.success(f"Welcome, {st.session_state.full_name}")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Posted Jobs", "0")

with col2:
    st.metric("Candidates", "0")

with col3:
    st.metric("Shortlisted", "0")

with col4:
    st.metric("Interviews", "0")

st.divider()

st.subheader("Create Job Post")

with st.form("job_form"):
    title = st.text_input("Job Title")
    company = st.text_input("Company Name")
    skills = st.text_input("Required Skills")
    experience = st.text_input("Experience Required")
    salary = st.text_input("Salary Range")
    description = st.text_area("Job Description")

    submit = st.form_submit_button("Create Job")

    if submit:
        st.success("Job creation will be connected with database in next phase.")

st.subheader("Candidate Ranking")
st.info("Resume ranking and shortlist pipeline will be connected here.")

if st.sidebar.button("Logout"):
    logout_session()
    st.switch_page("pages/Login.py")