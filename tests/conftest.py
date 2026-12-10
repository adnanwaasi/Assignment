"""Shared fixtures. Demo backends run with no artificial delays in tests."""

from __future__ import annotations

import os

os.environ.setdefault("UI_DEMO_STEP_DELAY", "0")
os.environ.setdefault("UI_DEMO_LATENCY", "0")
os.environ.setdefault("UI_BACKEND_MODE", "demo")

import pytest  # noqa: E402
import streamlit as st  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from mock_api.main import create_agent_app, create_rag_app  # noqa: E402
from ui.api.http_client import HttpAgentBackend, HttpRagBackend  # noqa: E402
from ui.demo.agent_backend import DemoAgentBackend  # noqa: E402
from ui.demo.rag_backend import DemoRagBackend  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_demo_backends():
    """The app shares demo backends between sessions; give every test its own."""
    st.cache_resource.clear()
    yield
    st.cache_resource.clear()


@pytest.fixture
def rag() -> DemoRagBackend:
    return DemoRagBackend(latency_s=0)


@pytest.fixture
def agent() -> DemoAgentBackend:
    return DemoAgentBackend(step_delay_s=0)


@pytest.fixture
def rag_http() -> HttpRagBackend:
    """The HTTP client talking to the mock API in-process."""
    client = TestClient(create_rag_app(DemoRagBackend(latency_s=0)), base_url="http://testserver")
    return HttpRagBackend("http://testserver", client=client)


@pytest.fixture
def agent_http() -> HttpAgentBackend:
    client = TestClient(
        create_agent_app(DemoAgentBackend(step_delay_s=0)), base_url="http://testserver"
    )
    return HttpAgentBackend("http://testserver", client=client)
