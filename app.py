"""Run with: python -m streamlit run app.py"""
import os

import streamlit as st
from dotenv import load_dotenv
from agent import create_agent

load_dotenv()
st.set_page_config(page_title="CineMate", page_icon="🎬")
st.title("🎬 CineMate")
st.caption("Movie suggestions powered by Gemini. No live database; movie facts may be inaccurate.")


def setting(name, default=""):
    if os.getenv(name):
        return os.environ[name]
    try:
        return st.secrets.get(name, default)
    except FileNotFoundError:
        return default


key = setting("GOOGLE_API_KEY") or setting("GEMINI_API_KEY")
if not key:
    st.info("Add GOOGLE_API_KEY to .env or your hosted app secrets, then restart the app.")
    st.stop()

if "movie_agent" not in st.session_state:
    try:
        chat, activity = create_agent(key, setting("GEMINI_MODEL", "gemini-flash-latest"),
                                      setting("GEMINI_TIMEOUT_SECONDS", "3600"))
        st.session_state.movie_agent = chat
        st.session_state.activity = activity
        st.session_state.messages = []
    except Exception as exc:
        st.error(str(getattr(exc, "message", exc)).replace(key, "[redacted]")[:1000])
        st.stop()

if st.button("New conversation"):
    del st.session_state.movie_agent
    st.rerun()
st.write("Try: Suggest five Hindi thrillers, or compare Inception and The Prestige.")
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("tools"):
            st.caption("Tools used: " + ", ".join(message["tools"]))

if question := st.chat_input("What would you like to watch?"):
    with st.chat_message("user"):
        st.markdown(question)
    st.session_state.activity.clear()
    try:
        with st.spinner("CineMate is thinking…"):
            response = st.session_state.movie_agent.send_message(question)
            if not response.text:
                raise RuntimeError("Gemini returned no answer. Please try again.")
        st.session_state.messages.extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": response.text, "tools": list(st.session_state.activity)},
        ])
        st.rerun()
    except Exception as exc:
        st.error(str(getattr(exc, "message", exc)).replace(key, "[redacted]")[:1000])
