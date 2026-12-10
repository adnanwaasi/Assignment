"""New run: pick a dataset, state an objective, and watch the agent work."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from ui.agent_views import live_run_panel
from ui.api.base import AgentBackend, BackendError, FilePayload
from ui.api.models import Dataset, RunRequest
from ui.components import page_header, show_backend_error
from ui.examples import AGENT_DEFAULT_EXAMPLES, AGENT_EXAMPLES
from ui.state import bootstrap, get_agent_backend, get_settings

LIVE_KEY = "agent_live"


def apply_example() -> None:
    choice = st.session_state.get("agent_example")
    if choice:
        st.session_state["agent_objective"] = choice
    st.session_state["agent_example"] = None


def schema_preview(backend: AgentBackend, dataset_id: str) -> None:
    cache: dict = st.session_state.setdefault("agent_schema_cache", {})
    key = (get_settings().mode, dataset_id)
    if key not in cache:
        try:
            cache[key] = backend.dataset_schema(dataset_id)
        except BackendError as exc:
            show_backend_error(exc, action="load the schema")
            return
    schema = cache[key]
    if not schema.tables:
        st.caption("This dataset has no tables.")
        return
    for tab, table in zip(st.tabs([t.name for t in schema.tables]), schema.tables, strict=True):
        with tab:
            rows = f"{table.row_count:,} rows, " if table.row_count is not None else ""
            st.caption(f"{rows}{len(table.columns)} columns")
            st.dataframe(
                pd.DataFrame(
                    [
                        {"column": c.name, "type": c.dtype, "nullable": c.nullable}
                        for c in table.columns
                    ]
                ),
                hide_index=True,
                width="stretch",
            )
            if table.sample_rows:
                st.caption("Sample rows")
                st.dataframe(pd.DataFrame(table.sample_rows), hide_index=True, width="stretch")


def upload_form(backend: AgentBackend) -> None:
    file = st.file_uploader(
        "Dataset file",
        type=["csv", "sqlite", "sqlite3", "db"],
        key="agent_upload",
        label_visibility="collapsed",
    )
    st.caption("The agent opens uploaded data read-only.")
    if st.button("Add dataset", icon=":material/add:", disabled=file is None):
        try:
            with st.spinner("Loading…"):
                dataset = backend.upload_dataset(FilePayload(file.name, file.getvalue(), file.type))
        except BackendError as exc:
            st.error(str(exc), icon=":material/error:")
            return
        st.session_state["agent_dataset_pending"] = dataset.dataset_id
        st.session_state["agent_flash"] = f"Added {dataset.name}. It's selected below."
        st.rerun()


def dataset_section(backend: AgentBackend, datasets: list[Dataset]) -> Dataset:
    by_id = {d.dataset_id: d for d in datasets}
    pending = st.session_state.pop("agent_dataset_pending", None)
    if pending in by_id:
        st.session_state["agent_dataset"] = pending
    if st.session_state.get("agent_dataset") not in by_id:
        st.session_state["agent_dataset"] = datasets[0].dataset_id

    st.subheader("Dataset", anchor=False)
    dataset_id = st.selectbox(
        "Dataset",
        list(by_id),
        format_func=lambda i: by_id[i].name,
        key="agent_dataset",
        label_visibility="collapsed",
    )
    dataset = by_id[dataset_id]
    kind = {"sqlite": "SQLite database", "csv": "CSV file"}.get(dataset.kind, dataset.kind)
    facts = [kind, f"{len(dataset.tables)} table{'s' if len(dataset.tables) != 1 else ''}"]
    if dataset.rows is not None:
        facts.append(f"{dataset.rows:,} rows")
    st.caption(f"{', '.join(facts)}. {dataset.description or ''}")
    with st.expander("Preview tables and columns", icon=":material/table_view:"):
        schema_preview(backend, dataset_id)
    with st.expander("Upload a CSV or SQLite file", icon=":material/upload_file:"):
        upload_form(backend)
    return dataset


def objective_section(backend: AgentBackend, dataset: Dataset) -> None:
    st.subheader("Objective", anchor=False)
    st.text_area(
        "What should the agent find out?",
        key="agent_objective",
        height=96,
        placeholder="For example: Which regions grew fastest last quarter and what drove it?",
    )
    st.pills(
        "Examples",
        AGENT_EXAMPLES.get(dataset.dataset_id, AGENT_DEFAULT_EXAMPLES),
        key="agent_example",
        on_change=apply_example,
        wrap=True,
    )
    limits = st.columns(2)
    max_steps = limits[0].number_input(
        "Step limit",
        min_value=3,
        max_value=50,
        value=15,
        key="agent_max_steps",
        help="If the agent reaches this many steps, it stops and summarises what it has.",
    )
    budget = limits[1].number_input(
        "Token budget",
        min_value=2_000,
        max_value=500_000,
        value=25_000,
        step=1_000,
        key="agent_budget",
        help="Prompt plus completion tokens for the whole run. When it runs out, the agent "
        "stops gracefully and summarises.",
    )
    st.caption(
        ":material/lock: Data is opened read-only, and the agent asks for your approval before "
        "it writes any file. These guardrails can't be switched off."
    )
    objective = (st.session_state.get("agent_objective") or "").strip()
    running = st.session_state.get(LIVE_KEY, False)
    if st.button(
        "Start run",
        type="primary",
        icon=":material/play_arrow:",
        disabled=len(objective) < 3 or running,
        help="Wait for the current run to finish or pause first." if running else None,
    ):
        request = RunRequest(
            dataset_id=dataset.dataset_id,
            objective=objective,
            max_steps=int(max_steps),
            token_budget=int(budget),
            require_approval=True,
        )
        try:
            state = backend.start_run(request)
        except BackendError as exc:
            show_backend_error(exc, action="start the run")
            return
        st.session_state["agent_run_id"] = state.run_id
        st.session_state[LIVE_KEY] = True
        st.rerun()


def main() -> None:
    bootstrap()
    backend = get_agent_backend()
    page_header(
        "Analyse a dataset",
        "Give the agent a dataset and a question. It plans, runs read-only queries, checks its "
        "work and drafts a report. It writes files only after you approve.",
    )
    message = st.session_state.pop("agent_flash", None)
    if message:
        st.success(message, icon=":material/check_circle:")

    try:
        datasets = backend.list_datasets()
    except BackendError as exc:
        show_backend_error(exc, action="load the datasets")
        return
    if not datasets:
        st.info(
            "No datasets yet. Upload a CSV or SQLite file to get started.",
            icon=":material/upload_file:",
        )
        upload_form(backend)
        return

    setup_left, setup_right = st.columns([2, 3], gap="large")
    with setup_left:
        dataset = dataset_section(backend, datasets)
    with setup_right:
        objective_section(backend, dataset)

    run_id = st.session_state.get("agent_run_id")
    if run_id:
        st.divider()
        live_run_panel(backend, run_id, LIVE_KEY)


main()
