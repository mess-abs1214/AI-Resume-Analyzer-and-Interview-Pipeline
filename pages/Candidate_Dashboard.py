import streamlit as st
from utils.session import require_role, logout_session

st.set_page_config(
    page_title="Candidate Dashboard | Smart AI",
    page_icon="👤",
    layout="wide"
)

require_role(["Candidate"])

st.title("👤 Candidate Dashboard")
st.success(f"Welcome, {st.session_state.full_name}")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("ATS Score", "0%")

with col2:
    st.metric("Recommended Jobs", "0")

with col3:
    st.metric("Applications", "0")

st.divider()

st.subheader("Resume Analysis")
uploaded_resume = st.file_uploader("Upload Resume", type=["pdf", "docx"])

if uploaded_resume:
    st.success("Resume uploaded successfully.")

st.subheader("Recommended Jobs")
st.info("Job recommendations will be connected in the next phase.")

st.subheader("AI Interview Questions")
st.info("Interview question generator will be connected here.")

if st.sidebar.button("Logout"):
    logout_session()
    st.switch_page("pages/Login.py")