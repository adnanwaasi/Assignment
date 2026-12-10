"""Small rendering helpers shared by several pages."""

from __future__ import annotations

import html
from datetime import UTC, datetime
from urllib.parse import urlparse

import streamlit as st

from ui.api.base import BackendError, BackendUnavailable, ContractError
from ui.state import get_settings

SETTINGS_PAGE = "ui/views/settings_page.py"

RUN_STATUS: dict[str, tuple[str, str, str]] = {
    # status: (label, badge colour, icon)
    "queued": ("Queued", "gray", ":material/schedule:"),
    "running": ("Running", "primary", ":material/progress_activity:"),
    "awaiting_approval": ("Waiting for your approval", "yellow", ":material/front_hand:"),
    "completed": ("Completed", "green", ":material/check_circle:"),
    "failed": ("Failed", "red", ":material/error:"),
    "cancelled": ("Cancelled", "gray", ":material/cancel:"),
    "budget_exhausted": ("Stopped at token budget", "orange", ":material/data_usage:"),
    "step_limit": ("Stopped at step limit", "orange", ":material/block:"),
}


def page_header(title: str, lede: str | None = None) -> None:
    """Page title, a one-sentence description, and a demo-data marker when relevant."""
    left, right = st.columns([5, 1], vertical_alignment="center")
    with left:
        st.title(title, anchor=False)
    with right:
        demo_badge()
    if lede:
        st.markdown(f'<p class="lede">{html.escape(lede)}</p>', unsafe_allow_html=True)


def demo_badge() -> None:
    if get_settings().is_demo:
        st.badge(
            "Demo data",
            icon=":material/science:",
            color="gray",
            help="This page uses the built-in demo backend. Connect your APIs in Backend settings.",
        )


def show_backend_error(exc: Exception, *, action: str) -> None:
    """Explain a failed backend call in plain words and point to the fix."""
    if isinstance(exc, BackendUnavailable):
        st.error(str(exc), icon=":material/cloud_off:")
    elif isinstance(exc, ContractError):
        st.error(f"Couldn't {action}. {exc}", icon=":material/data_object:")
    elif isinstance(exc, BackendError):
        st.error(f"Couldn't {action}. {exc}", icon=":material/error:")
    else:
        st.error(f"Couldn't {action}: {exc}", icon=":material/error:")
    if not get_settings().is_demo:
        st.page_link(SETTINGS_PAGE, label="Open backend settings", icon=":material/settings:")


def sidebar_backend_status() -> None:
    """A quiet line at the bottom of the sidebar saying where data comes from."""
    settings = get_settings()
    with st.sidebar:
        st.space("small")
        if settings.is_demo:
            st.caption(":material/science: Using built-in demo data. No backend needed.")
        else:
            st.caption(
                f":material/cloud: Live APIs  \nKnowledge: {host(settings.rag_url)}  \n"
                f"Agent: {host(settings.agent_url)}"
            )


def run_status_badge(status: str) -> None:
    label, color, icon = RUN_STATUS.get(status, (status, "gray", ":material/help:"))
    st.badge(label, icon=icon, color=color)  # type: ignore[arg-type]


def run_status_label(status: str) -> str:
    return RUN_STATUS.get(status, (status, "", ""))[0]


def host(url: str) -> str:
    parsed = urlparse(url)
    return parsed.netloc + parsed.path.rstrip("/") if parsed.netloc else url


def fmt_datetime(value: datetime | None) -> str:
    if value is None:
        return "never"
    return value.astimezone().strftime("%d %b %Y, %H:%M")


def fmt_relative(value: datetime | None) -> str:
    if value is None:
        return "never"
    seconds = (datetime.now(UTC) - value.astimezone(UTC)).total_seconds()
    if seconds < 60:
        return "just now"
    if seconds < 3600:
        minutes = int(seconds // 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    if seconds < 86400:
        hours = int(seconds // 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    return fmt_datetime(value)


def fmt_duration(start: datetime | None, end: datetime | None) -> str:
    if start is None or end is None:
        return ""
    seconds = max(0, int((end - start).total_seconds()))
    return f"{seconds // 60}m {seconds % 60:02d}s" if seconds >= 60 else f"{seconds}s"


def fmt_percent(fraction: float | None) -> str:
    return "n/a" if fraction is None else f"{fraction * 100:.0f}%"
