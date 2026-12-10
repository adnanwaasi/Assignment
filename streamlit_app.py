"""Entry point: `streamlit run streamlit_app.py`.

One app with two sections, one per capstone option. Each page is a script in
ui/views/. Data comes from the built-in demo backends or from your FastAPI
services, chosen in Backend settings (or with UI_BACKEND_MODE=live).
"""

from __future__ import annotations

import streamlit as st

from ui import theme
from ui.components import sidebar_backend_status
from ui.state import bootstrap

st.set_page_config(
    page_title="Capstone console",
    page_icon=":material/fact_check:",
    layout="wide",
    initial_sidebar_state="expanded",
)
bootstrap()
theme.inject()

pages = {
    "": [
        st.Page(
            "ui/views/home.py", title="Overview", icon=":material/space_dashboard:", default=True
        ),
    ],
    "Knowledge assistant": [
        st.Page("ui/views/kb_ask.py", title="Ask", icon=":material/forum:", url_path="ask"),
        st.Page(
            "ui/views/kb_documents.py",
            title="Knowledge base",
            icon=":material/folder_open:",
            url_path="knowledge-base",
        ),
        st.Page(
            "ui/views/kb_evaluation.py",
            title="Answer quality",
            icon=":material/rule:",
            url_path="answer-quality",
        ),
    ],
    "Data agent": [
        st.Page(
            "ui/views/agent_run.py",
            title="New run",
            icon=":material/play_circle:",
            url_path="new-run",
        ),
        st.Page(
            "ui/views/agent_history.py",
            title="Run history",
            icon=":material/history:",
            url_path="run-history",
        ),
        st.Page(
            "ui/views/agent_evaluation.py",
            title="Task success",
            icon=":material/monitoring:",
            url_path="task-success",
        ),
    ],
    "Settings": [
        st.Page(
            "ui/views/settings_page.py",
            title="Backend settings",
            icon=":material/settings:",
            url_path="settings",
        ),
    ],
}

navigation = st.navigation(pages)
navigation.run()
sidebar_backend_status()
