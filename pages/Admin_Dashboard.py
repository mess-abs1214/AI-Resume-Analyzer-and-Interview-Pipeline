import streamlit as st
import pandas as pd

from utils.session import require_role, logout_session
from database.crud import get_all_users, count_all_users, count_users_by_role

st.set_page_config(
    page_title="Admin Dashboard | Smart AI",
    page_icon="🛡️",
    layout="wide"
)

require_role(["Admin"])

st.title("🛡️ Admin Dashboard")
st.success(f"Welcome, {st.session_state.full_name}")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Users", count_all_users())

with col2:
    st.metric("Candidates", count_users_by_role("Candidate"))

with col3:
    st.metric("HR Users", count_users_by_role("HR"))

with col4:
    st.metric("Admins", count_users_by_role("Admin"))

st.divider()

st.subheader("Registered Users")

users = get_all_users()

if users:
    df = pd.DataFrame(users, columns=["ID", "Full Name", "Email", "Role", "Created At"])
    st.dataframe(df, use_container_width=True)
else:
    st.info("No users found.")

if st.sidebar.button("Logout"):
    logout_session()
    st.switch_page("pages/Login.py")