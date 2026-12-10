"""Backend settings: demo data or your live APIs, plus a connection check."""

from __future__ import annotations

import time
from dataclasses import replace
from urllib.parse import urlparse

import streamlit as st

from ui.api.base import BackendError
from ui.components import page_header
from ui.state import (
    bootstrap,
    get_agent_backend,
    get_rag_backend,
    get_settings,
    reset_demo_data,
    set_settings,
)

MODE_LABELS = {
    "demo": "Built-in demo data (no backend needed)",
    "live": "Live APIs (your FastAPI services)",
}

ENV_TABLE = """
| Variable | Default | What it sets |
|---|---|---|
| `UI_BACKEND_MODE` | `demo` | `demo` or `live` |
| `RAG_API_URL` | `http://localhost:8000` | Knowledge assistant API base URL |
| `AGENT_API_URL` | `http://localhost:8001` | Data agent API base URL |
| `UI_API_TIMEOUT` | `30` | Seconds to wait for ordinary requests |
| `UI_API_TOKEN` | not set | Sent as `Authorization: Bearer <token>` |
| `UI_DEMO_STEP_DELAY` | `0.8` | Seconds between demo agent steps |
| `UI_DEMO_LATENCY` | `0.35` | Simulated demo answer latency |
"""


def valid_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def check_connections() -> None:
    for name, getter in (
        ("Knowledge assistant API", get_rag_backend),
        ("Data agent API", get_agent_backend),
    ):
        started = time.perf_counter()
        try:
            health = getter().health()
        except BackendError as exc:
            st.error(f"{name}: {exc}", icon=":material/cloud_off:")
            continue
        elapsed = (time.perf_counter() - started) * 1000
        version = f", version {health.version}" if health.version else ""
        st.success(
            f"{name}: reachable, status “{health.status}”{version}, {elapsed:.0f} ms.",
            icon=":material/cloud_done:",
        )


def main() -> None:
    bootstrap()
    settings = get_settings()
    page_header(
        "Backend settings",
        "Choose where the pages get their data. Changes last for this browser session; set "
        "environment variables to change the defaults.",
    )

    form_col, _ = st.columns([3, 2])
    with form_col, st.form("backend-settings", border=True):
        mode = st.radio(
            "Data source",
            list(MODE_LABELS),
            format_func=MODE_LABELS.get,
            index=0 if settings.is_demo else 1,
        )
        rag_url = st.text_input(
            "Knowledge assistant API URL",
            settings.rag_url,
            help="Base URL of the service that implements /ask, /documents, /reindex and /eval.",
        )
        agent_url = st.text_input(
            "Data agent API URL",
            settings.agent_url,
            help="Base URL of the service that implements /run, /runs, /datasets and /eval.",
        )
        timeout = st.number_input(
            "Request timeout in seconds",
            min_value=1,
            max_value=600,
            value=int(settings.timeout_s),
            step=5,
        )
        token = st.text_input(
            "API token (optional)",
            type="password",
            placeholder="A token is set" if settings.api_token else "No token set",
            help="Sent as Authorization: Bearer <token>. Held in memory for this session only. "
            "Leave empty to keep the current token; set UI_API_TOKEN for a default.",
        )
        saved = st.form_submit_button("Save settings", type="primary")

    if saved:
        rag_url, agent_url = rag_url.strip().rstrip("/"), agent_url.strip().rstrip("/")
        bad = [
            label
            for label, value in (("Knowledge assistant", rag_url), ("Data agent", agent_url))
            if not valid_url(value)
        ]
        if bad:
            st.error(
                f"Enter a full URL starting with http:// or https:// for: {', '.join(bad)}.",
                icon=":material/link_off:",
            )
        else:
            settings = replace(
                settings,
                mode=mode,
                rag_url=rag_url,
                agent_url=agent_url,
                timeout_s=float(timeout),
                api_token=token.strip() or settings.api_token,
            )
            set_settings(settings)
            st.success(
                "Saved. Pages now use the built-in demo data."
                if settings.is_demo
                else "Saved. Pages now call your APIs. Check the connection below.",
                icon=":material/check_circle:",
            )

    st.subheader("Connection check", anchor=False)
    st.markdown("Calls `GET /health` on both services with the settings above.")
    if st.button("Test connections", icon=":material/network_check:"):
        check_connections()

    with st.expander("Environment variables"):
        st.markdown(ENV_TABLE)
        st.caption(
            "A .env file in the project folder is read at start-up. Real environment "
            "variables take precedence."
        )

    if settings.is_demo:
        with st.expander("Reset demo data"):
            st.markdown(
                "Restores the demo documents, datasets and runs for everyone using this app, "
                "and clears this session's conversation and evaluations."
            )
            if st.button("Reset demo data", icon=":material/restart_alt:"):
                reset_demo_data()
                st.success("Demo data restored.", icon=":material/check_circle:")


main()
