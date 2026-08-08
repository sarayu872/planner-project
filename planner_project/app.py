import streamlit as st

from database import Base, engine
from auth import login, register

Base.metadata.create_all(bind=engine)

st.set_page_config(
    page_title="Planner",
    layout="wide"
)

st.title("📒 Personal Planner")

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "username" not in st.session_state:
    st.session_state.username = None

if st.session_state.user_id is None:

    option = st.sidebar.radio(
        "Menu",
        ["Login", "Sign Up"]
    )

    if option == "Login":

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login"):

            user = login(username, password)

            if user:
                st.session_state.user_id = user.id
                st.session_state.username = user.username
                st.success("Login Successful")
                st.sidebar.success(f"👋 {st.session_state.username}")
                st.sidebar.info("Select a page from the sidebar.")
                st.rerun()

            else:
                st.error("Invalid credentials")

    else:

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Create Account"):

            if register(username, password):
                st.success("Account Created")

            else:
                st.error("Username already exists")

else:

    st.success(f"Welcome {st.session_state.username}")

    st.info(
        "Use the sidebar to navigate once the pages are created."
    )
    if st.button("Logout"):
        st.session_state.user_id = None
        st.session_state.username = None
        st.rerun()