"""Run history: every agent run, with its report and trace."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from ui.agent_views import live_run_panel
from ui.api.base import BackendError
from ui.api.models import RunSummary
from ui.components import fmt_duration, page_header, run_status_label, show_backend_error
from ui.state import bootstrap, get_agent_backend

LIVE_KEY = "history_live"


def runs_frame(runs: list[RunSummary], dataset_names: dict[str, str]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "run_id": r.run_id,
                "started": r.created_at.astimezone(),
                "objective": r.objective,
                "dataset": dataset_names.get(r.dataset_id, r.dataset_id),
                "status": run_status_label(r.status),
                "steps": r.steps,
                "tokens": r.total_tokens,
                "duration": fmt_duration(r.created_at, r.finished_at),
            }
            for r in runs
        ]
    )


def main() -> None:
    bootstrap()
    backend = get_agent_backend()
    page_header(
        "Run history",
        "Every run with its status, steps and token use. Select a run to read its report and "
        "trace, or to decide on a file write it's waiting for.",
    )
    try:
        runs = backend.list_runs()
        dataset_names = {d.dataset_id: d.name for d in backend.list_datasets()}
    except BackendError as exc:
        show_backend_error(exc, action="load the run history")
        return

    if not runs:
        st.info("No runs yet. Start one to see it here.", icon=":material/history:")
        st.page_link("ui/views/agent_run.py", label="Start a run", icon=":material/play_circle:")
        return

    waiting = sum(1 for r in runs if r.status == "awaiting_approval")
    if waiting:
        st.markdown(
            f":yellow-badge[:material/front_hand: {waiting} run{'s' if waiting != 1 else ''} "
            "waiting for your approval]"
        )

    frame = runs_frame(runs, dataset_names)
    event = st.dataframe(
        frame,
        key="history_table",
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
        column_order=["started", "objective", "dataset", "status", "steps", "tokens", "duration"],
        column_config={
            "started": st.column_config.DatetimeColumn(
                "Started", format="D MMM, HH:mm:ss", width=130
            ),
            "objective": st.column_config.TextColumn("Objective", width=300),
            "dataset": st.column_config.TextColumn("Dataset", width=130),
            "status": st.column_config.TextColumn("Status", width=170),
            "steps": st.column_config.NumberColumn("Steps", width=60),
            "tokens": st.column_config.NumberColumn("Tokens", format="localized", width=80),
            "duration": st.column_config.TextColumn("Took", width=60),
        },
    )
    rows = event.selection.rows if event else []
    if not rows:
        st.caption("Select a run to open it.")
        st.session_state[LIVE_KEY] = False
        return
    run_id = frame.iloc[rows[0]]["run_id"]
    if st.session_state.get("history_run_id") != run_id:
        st.session_state["history_run_id"] = run_id
        st.session_state[LIVE_KEY] = False
    st.divider()
    live_run_panel(backend, run_id, LIVE_KEY)


main()
