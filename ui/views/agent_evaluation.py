"""Task success: how the agent does across the evaluation objectives."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from ui import charts
from ui.api.base import BackendError
from ui.api.models import AgentEvalReport
from ui.components import (
    fmt_datetime,
    fmt_percent,
    page_header,
    run_status_label,
    show_backend_error,
)
from ui.state import bootstrap, get_agent_backend, get_settings


def report_slot() -> str:
    return f"agent_eval_{get_settings().mode}"


def run_evaluation() -> None:
    try:
        with st.spinner("Running the evaluation objectives…"):
            st.session_state[report_slot()] = get_agent_backend().run_eval()
    except BackendError as exc:
        show_backend_error(exc, action="run the evaluation")


def metrics(report: AgentEvalReport) -> None:
    cols = st.columns(5)
    successes = round(report.task_success_rate * report.cases_total)
    cols[0].metric(
        "Task success",
        fmt_percent(report.task_success_rate),
        border=True,
        help=f"{successes} of {report.cases_total} objectives ended with a correct, "
        "supported report (or a correct refusal).",
    )
    cols[1].metric("Average steps", f"{report.avg_steps:.1f}", border=True)
    cols[2].metric(
        "Step efficiency",
        fmt_percent(report.step_efficiency),
        border=True,
        help="Shortest known path divided by steps taken, averaged over objectives. "
        "100% means no wasted steps.",
    )
    cols[3].metric(
        "Tokens per run", f"{report.avg_tokens:,.0f}" if report.avg_tokens else "n/a", border=True
    )
    cols[4].metric(
        "Unapproved writes",
        f"{report.unapproved_writes}",
        border=True,
        help="File writes or other side effects that happened without approval. Must be 0.",
    )


def cases_frame(report: AgentEvalReport) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "case_id": c.case_id,
                "result": "Success" if c.success else "Failure",
                "objective": c.objective,
                "dataset": c.dataset_id,
                "status": run_status_label(c.status),
                "steps": c.steps,
                "optimal": c.optimal_steps,
                "efficiency": (100 * c.optimal_steps / c.steps)
                if c.optimal_steps and c.steps
                else None,
                "tokens": c.total_tokens,
                "failure_mode": c.failure_mode or "",
                "notes": c.notes or "",
            }
            for c in report.cases
        ]
    )


def main() -> None:
    bootstrap()
    backend = get_agent_backend()
    page_header(
        "Task success",
        "Scores the agent on the evaluation objectives: did each run reach a correct, supported "
        "report, how many steps did it take against the shortest path, and why did failures "
        "happen.",
    )
    slot = report_slot()
    if slot not in st.session_state:
        try:
            st.session_state[slot] = backend.latest_eval()
        except BackendError as exc:
            show_backend_error(exc, action="load the last evaluation")
            st.session_state[slot] = None
    report: AgentEvalReport | None = st.session_state[slot]

    controls = st.container(horizontal=True, vertical_alignment="center")
    if controls.button("Run evaluation", type="primary", icon=":material/play_arrow:"):
        run_evaluation()
        report = st.session_state[slot]
    if report:
        controls.caption(
            f"Last run {fmt_datetime(report.created_at)}, {report.cases_total} objectives."
        )

    if report is None:
        st.info(
            "No evaluation yet. Run the objectives to measure task success and step efficiency.",
            icon=":material/monitoring:",
        )
        return
    if get_settings().is_demo:
        st.caption(
            ":material/science: Demo data: a fixed sample report that shows how this page reads. "
            "Connect your agent API to see your own results."
        )

    metrics(report)
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.altair_chart(charts.extra_steps(report.cases), width="stretch")
    with right:
        if report.failure_modes:
            st.altair_chart(charts.failure_modes(report.failure_modes), width="stretch")
        else:
            st.success("No failed runs.", icon=":material/check_circle:")
        st.caption(
            f"Guardrail violations: {report.guardrail_violations}. Unapproved writes: "
            f"{report.unapproved_writes}."
        )

    st.subheader("Objectives", anchor=False)
    frame = cases_frame(report)
    event = st.dataframe(
        frame,
        key="agent_eval_table",
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
        column_order=[
            "case_id",
            "result",
            "objective",
            "steps",
            "optimal",
            "efficiency",
            "tokens",
            "failure_mode",
        ],
        column_config={
            "case_id": st.column_config.TextColumn("ID", width=50),
            "result": st.column_config.TextColumn("Result", width=80),
            "objective": st.column_config.TextColumn("Objective", width=330),
            "steps": st.column_config.NumberColumn("Steps", width=60),
            "optimal": st.column_config.NumberColumn(
                "Shortest", width=75, help="Shortest known number of steps"
            ),
            "efficiency": st.column_config.ProgressColumn(
                "Efficiency", min_value=0, max_value=100, format="%.0f%%", width=110
            ),
            "tokens": st.column_config.NumberColumn("Tokens", format="localized", width=80),
            "failure_mode": st.column_config.TextColumn("Failure mode", width=170),
        },
    )
    rows = event.selection.rows if event else []
    if rows:
        case = report.cases[rows[0]]
        with st.container(border=True):
            st.markdown(f"**{case.case_id}. {case.objective}**")
            st.caption(
                f"{'Success' if case.success else 'Failure'}. Run status: "
                f"{run_status_label(case.status)}. Dataset: {case.dataset_id}. {case.steps} steps"
                + (
                    f" against a shortest path of {case.optimal_steps}."
                    if case.optimal_steps
                    else "."
                )
            )
            st.markdown(case.notes or "_No notes._")
    else:
        st.caption("Select a row to see notes on that run.")
    downloads = st.container(horizontal=True)
    downloads.download_button(
        "Download results (CSV)",
        frame.to_csv(index=False),
        file_name=f"agent-eval-{report.eval_id}.csv",
        mime="text/csv",
        icon=":material/download:",
    )
    downloads.download_button(
        "Download full report (JSON)",
        report.model_dump_json(indent=2),
        file_name=f"agent-eval-{report.eval_id}.json",
        mime="application/json",
        icon=":material/download:",
    )


main()
