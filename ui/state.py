"""Session state: backend settings and the backend objects that pages use.

Every page calls `bootstrap()` first, so a page also works when run on its own
(for example from a test). The demo backends are shared by every browser session
of the running app, like a real backend would be, so a page refresh keeps
uploaded documents and runs. HTTP clients are kept per session, keyed by settings.
"""

from __future__ import annotations

import hashlib
import uuid
from collections.abc import Callable
from typing import TypeVar

import streamlit as st

from ui.api.base import AgentBackend, RagBackend
from ui.api.http_client import HttpAgentBackend, HttpRagBackend
from ui.demo.agent_backend import DemoAgentBackend
from ui.demo.rag_backend import DemoRagBackend
from ui.settings import BackendSettings

T = TypeVar("T")

SETTINGS_KEY = "backend_settings"


def new_session_id() -> str:
    return uuid.uuid4().hex[:12]


def bootstrap() -> None:
    """Initialise session defaults. Safe to call on every run and from any page."""
    if SETTINGS_KEY not in st.session_state:
        st.session_state[SETTINGS_KEY] = BackendSettings.from_env()
    st.session_state.setdefault("kb_session_id", new_session_id())
    st.session_state.setdefault("kb_messages", [])


def get_settings() -> BackendSettings:
    bootstrap()
    return st.session_state[SETTINGS_KEY]


def set_settings(settings: BackendSettings) -> None:
    st.session_state[SETTINGS_KEY] = settings


def _fingerprint(secret: str | None) -> str:
    return hashlib.sha256(secret.encode()).hexdigest()[:12] if secret else ""


def _cached(slot: str, key: tuple[object, ...], factory: Callable[[], T]) -> T:
    entry = st.session_state.get(slot)
    if entry is not None and entry[0] == key:
        return entry[1]
    if entry is not None and hasattr(entry[1], "close"):
        entry[1].close()
    backend = factory()
    st.session_state[slot] = (key, backend)
    return backend


@st.cache_resource(show_spinner=False)
def _demo_rag(latency_s: float) -> DemoRagBackend:
    return DemoRagBackend(latency_s=latency_s)


@st.cache_resource(show_spinner=False)
def _demo_agent(step_delay_s: float) -> DemoAgentBackend:
    return DemoAgentBackend(step_delay_s=step_delay_s)


def get_rag_backend() -> RagBackend:
    s = get_settings()
    if s.is_demo:
        return _demo_rag(s.demo_latency_s)
    key = ("live", s.rag_url, s.timeout_s, _fingerprint(s.api_token))
    return _cached(
        "_rag_live",
        key,
        lambda: HttpRagBackend(s.rag_url, timeout_s=s.timeout_s, api_token=s.api_token),
    )


def get_agent_backend() -> AgentBackend:
    s = get_settings()
    if s.is_demo:
        return _demo_agent(s.demo_step_delay_s)
    key = ("live", s.agent_url, s.timeout_s, _fingerprint(s.api_token))
    return _cached(
        "_agent_live",
        key,
        lambda: HttpAgentBackend(s.agent_url, timeout_s=s.timeout_s, api_token=s.api_token),
    )


def reset_conversation() -> None:
    """Start a new knowledge-assistant conversation (fresh session id, empty history)."""
    st.session_state["kb_messages"] = []
    st.session_state["kb_session_id"] = new_session_id()


def reset_demo_data() -> None:
    """Rebuild the demo backends and forget anything in this session that refers to them."""
    _demo_rag.clear()
    _demo_agent.clear()
    for key in (
        "agent_run_id",
        "agent_live",
        "history_run_id",
        "history_live",
        "kb_eval_demo",
        "agent_eval_demo",
        "agent_schema_cache",
    ):
        st.session_state.pop(key, None)
    reset_conversation()
