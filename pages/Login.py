import streamlit as st
from database.database import init_db
from database.auth import login_user
from utils.session import init_session, login_session

st.set_page_config(
    page_title="Login | Smart AI",
    page_icon="🔐",
    layout="centered"
)

init_db()
init_session()

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #050505, #111827, #020617);
    color: white;
}

.login-box {
    background: rgba(255, 255, 255, 0.06);
    padding: 35px;
    border-radius: 20px;
    border: 1px solid rgba(255,255,255,0.12);
    box-shadow: 0 0 35px rgba(56,189,248,0.18);
}

.title {
    text-align: center;
    font-size: 34px;
    font-weight: 800;
    color: #38bdf8;
}

.subtitle {
    text-align: center;
    color: #cbd5e1;
    margin-bottom: 25px;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="title">Smart AI</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">AI Resume Analyzer & Interview Pipeline</div>', unsafe_allow_html=True)

with st.container():
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    login_btn = st.button("Login", use_container_width=True)

    if login_btn:
        if not email or not password:
            st.error("Please enter email and password.")
        else:
            success, message, user = login_user(email, password)

            if success:
                login_session(user)
                st.success(message)

                if user["role"] == "Candidate":
                    st.switch_page("pages/Candidate_Dashboard.py")
                elif user["role"] == "HR":
                    st.switch_page("pages/HR_Dashboard.py")
                elif user["role"] == "Admin":
                    st.switch_page("pages/Admin_Dashboard.py")
            else:
                st.error(message)

st.divider()

if st.button("Create New Account", use_container_width=True):
    st.switch_page("pages/Register.py")