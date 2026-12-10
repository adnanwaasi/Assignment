"""Overview: what each assistant does, its current state, and where each requirement shows."""

from __future__ import annotations

import streamlit as st

from ui.api.base import BackendError
from ui.components import fmt_percent, fmt_relative, page_header, show_backend_error
from ui.state import bootstrap, get_agent_backend, get_rag_backend, get_settings

ASK = "ui/views/kb_ask.py"
DOCS = "ui/views/kb_documents.py"
KB_EVAL = "ui/views/kb_evaluation.py"
RUN = "ui/views/agent_run.py"
HISTORY = "ui/views/agent_history.py"
AGENT_EVAL = "ui/views/agent_evaluation.py"

KB_REQUIREMENTS = [
    ("Answers cite the source with section or page", ASK),
    ("Out-of-corpus questions are declined, not guessed", ASK),
    ("Follow-up questions use the conversation", ASK),
    ("Filter by document type, product or version", ASK),
    ("Add, update or remove documents and re-index", DOCS),
    ("Hit rate@k and groundedness on 20+ golden questions", KB_EVAL),
]
AGENT_REQUIREMENTS = [
    ("Plan, act, observe, verify, finalize with a stop condition", RUN),
    ("Typed tools: schema, SQL, calculation, file writing", RUN),
    ("Read-only data access and prompt-injection defence", RUN),
    ("Step limit and per-run token budget with graceful stop", RUN),
    ("Human approval before any file write", RUN),
    ("Full step and tool-call trace for every run", HISTORY),
    ("Task success and step efficiency on 10+ objectives", AGENT_EVAL),
]


def knowledge_assistant() -> None:
    st.subheader("Knowledge assistant", anchor=False)
    st.markdown(
        "Answers natural-language questions strictly from company documents, cites the "
        "section or page it used, and says when the documents don't cover a question."
    )
    backend = get_rag_backend()
    try:
        stats = backend.index_stats()
        latest = st.session_state.get(f"kb_eval_{get_settings().mode}")
        latest = latest or backend.latest_eval()
    except BackendError as exc:
        show_backend_error(exc, action="reach the knowledge assistant")
        return
    m1, m2, m3 = st.columns(3)
    m1.metric("Documents", f"{stats.documents:,}")
    m2.metric("Chunks", f"{stats.chunks:,}")
    m3.metric("Changes waiting", f"{stats.pending_changes:,}")
    if latest:
        st.caption(
            f"Last evaluation {fmt_relative(latest.created_at)}: hit rate@{latest.k} "
            f"{fmt_percent(latest.hit_rate_at_k)}, groundedness {fmt_percent(latest.groundedness)}."
        )
    else:
        st.caption("Not evaluated yet in this session.")
    links = st.container(horizontal=True, gap="small")
    with links:
        st.page_link(ASK, label="Ask a question", icon=":material/forum:")
        st.page_link(DOCS, label="Manage documents", icon=":material/folder_open:")


def data_agent() -> None:
    st.subheader("Data agent", anchor=False)
    st.markdown(
        "Takes a CSV or SQLite dataset and a question, plans and runs read-only queries, "
        "checks its numbers, and drafts a Markdown report that's saved only with your approval."
    )
    backend = get_agent_backend()
    try:
        datasets = backend.list_datasets()
        runs = backend.list_runs()
        latest = st.session_state.get(f"agent_eval_{get_settings().mode}")
        latest = latest or backend.latest_eval()
    except BackendError as exc:
        show_backend_error(exc, action="reach the data agent")
        return
    waiting = sum(1 for r in runs if r.status == "awaiting_approval")
    m1, m2, m3 = st.columns(3)
    m1.metric("Datasets", f"{len(datasets):,}")
    m2.metric("Runs", f"{len(runs):,}")
    m3.metric("Waiting for approval", f"{waiting:,}")
    if latest:
        st.caption(
            f"Last evaluation {fmt_relative(latest.created_at)}: task success "
            f"{fmt_percent(latest.task_success_rate)}, step efficiency "
            f"{fmt_percent(latest.step_efficiency)}."
        )
    else:
        st.caption("Not evaluated yet in this session.")
    links = st.container(horizontal=True, gap="small")
    with links:
        st.page_link(RUN, label="Start a run", icon=":material/play_circle:")
        st.page_link(HISTORY, label="See past runs", icon=":material/history:")


def requirement_map() -> None:
    with st.expander("Where each capstone requirement shows up", icon=":material/checklist:"):
        kb_col, agent_col = st.columns(2, gap="large")
        with kb_col:
            st.markdown("**Knowledge assistant**")
            for label, page in KB_REQUIREMENTS:
                st.page_link(page, label=label, icon=":material/subdirectory_arrow_right:")
        with agent_col:
            st.markdown("**Data agent**")
            for label, page in AGENT_REQUIREMENTS:
                st.page_link(page, label=label, icon=":material/subdirectory_arrow_right:")


def main() -> None:
    bootstrap()
    page_header(
        "Capstone console",
        "Two assistants built for traceability: one answers from company documents with "
        "citations, the other analyses data and asks before it writes anything.",
    )
    left, right = st.columns(2, gap="large", divider=True)
    with left:
        knowledge_assistant()
    with right:
        data_agent()
    st.space("medium")
    requirement_map()


main()
