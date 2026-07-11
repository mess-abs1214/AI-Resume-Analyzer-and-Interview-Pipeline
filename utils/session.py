import streamlit as st


def init_session():
    defaults = {
        "logged_in": False,
        "user_id": None,
        "full_name": None,
        "email": None,
        "role": None
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def login_session(user):
    st.session_state.logged_in = True
    st.session_state.user_id = user["id"]
    st.session_state.full_name = user["full_name"]
    st.session_state.email = user["email"]
    st.session_state.role = user["role"]


def logout_session():
    st.session_state.clear()


def require_login():
    init_session()

    if not st.session_state.logged_in:
        st.warning("Please login first.")
        st.switch_page("pages/Login.py")


def require_role(allowed_roles):
    require_login()

    if st.session_state.role not in allowed_roles:
        st.error("Access denied.")
        st.stop()