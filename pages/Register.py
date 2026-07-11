import streamlit as st
from database.database import init_db
from database.auth import register_user, is_valid_email

st.set_page_config(
    page_title="Register | Smart AI",
    page_icon="📝",
    layout="centered"
)

init_db()

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #050505, #111827, #020617);
    color: white;
}

.title {
    text-align: center;
    font-size: 34px;
    font-weight: 800;
    color: #22c55e;
}

.subtitle {
    text-align: center;
    color: #cbd5e1;
    margin-bottom: 25px;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="title">Create Account</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Join Smart AI Recruitment Platform</div>', unsafe_allow_html=True)

full_name = st.text_input("Full Name")
email = st.text_input("Email")
password = st.text_input("Password", type="password")
confirm_password = st.text_input("Confirm Password", type="password")
role = st.selectbox("Select Role", ["Candidate", "HR", "Admin"])

register_btn = st.button("Register", use_container_width=True)

if register_btn:
    if not full_name or not email or not password or not confirm_password:
        st.error("Please fill all fields.")

    elif not is_valid_email(email):
        st.error("Please enter a valid email address.")

    elif len(password) < 6:
        st.error("Password must be at least 6 characters.")

    elif password != confirm_password:
        st.error("Passwords do not match.")

    else:
        success, message = register_user(full_name, email, password, role)

        if success:
            st.success(message)
            st.switch_page("pages/Login.py")
        else:
            st.error(message)

st.divider()

if st.button("Already have an account? Login", use_container_width=True):
    st.switch_page("pages/Login.py")