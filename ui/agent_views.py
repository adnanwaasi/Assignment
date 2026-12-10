"""Rendering for agent runs, shared by the New run and Run history pages.

A run panel polls the backend while the run is active (through a Streamlit
fragment that re-runs on a timer) and stops polling once the run finishes or
waits for approval.
"""

from __future__ import annotations

import html
import json

import pandas as pd
import streamlit as st

from ui.api.base import AgentBackend, BackendError
from ui.api.models import ApprovalDecision, RunState, TraceEvent
from ui.components import fmt_datetime, fmt_duration, run_status_badge, show_backend_error
from ui.text import escape_dollars

POLL_SECONDS = 1.0

PHASE_LABEL = {
    "plan": "Plan",
    "act": "Act",
    "observe": "Observe",
    "verify": "Verify",
    "finalize": "Finalize",
    "guardrail": "Guardrail",
    "approval": "Approval",
}
PHASE_ICON = {
    "plan": ":material/route:",
    "act": ":material/build:",
    "observe": ":material/visibility:",
    "verify": ":material/fact_check:",
    "finalize": ":material/flag:",
    "guardrail": ":material/shield:",
    "approval": ":material/front_hand:",
}
STATUS_BADGE = {
    "error": ":red-badge[Failed]",
    "blocked": ":orange-badge[Blocked]",
    "flagged": ":orange-badge[Flagged]",
}
STEP_MARK = {
    "pending": ":material/radio_button_unchecked:",
    "in_progress": ":material/pending:",
    "done": ":material/check_circle:",
    "skipped": ":material/do_not_disturb_on:",
    "failed": ":material/cancel:",
}


def phase_loop_html(state: RunState) -> str:
    """Plan, then the act/observe/verify loop with its tool-call count, then finalize."""
    seen = {e.phase for e in state.events}
    tool_calls = sum(1 for e in state.events if e.tool)
    current = state.phase if (state.is_active or state.status == "awaiting_approval") else None

    def chip(phase: str) -> str:
        css = "phase"
        if phase == current:
            css += " current"
        elif phase in seen:
            css += " seen"
        return f'<span class="{css}">{PHASE_LABEL[phase]}</span>'

    sep = '<span class="sep" aria-hidden="true">→</span>'
    calls = f"{tool_calls} tool call{'s' if tool_calls != 1 else ''}"
    loop = (
        f'<span class="loop">{chip("act")}{sep}{chip("observe")}{sep}{chip("verify")}'
        f'<span class="count">{calls}</span></span>'
    )
    label = html.escape(
        f"Current phase: {PHASE_LABEL.get(current or '', 'none')}. {calls} so far.", quote=True
    )
    return (
        f'<div class="phase-loop" role="img" aria-label="{label}">'
        f"{chip('plan')}{sep}{loop}{sep}{chip('finalize')}</div>"
    )


def render_meters(state: RunState) -> None:
    steps_col, tokens_col = st.columns(2, gap="large")
    with steps_col:
        st.progress(
            min(state.step / state.max_steps, 1.0) if state.max_steps else 0.0,
            text=f"Steps: {state.step} of {state.max_steps}",
        )
    with tokens_col:
        usage = state.usage
        st.progress(
            usage.fraction_used,
            text=(
                f"Tokens: {usage.total_tokens:,} of {usage.budget:,} "
                f"({usage.prompt_tokens:,} prompt, {usage.completion_tokens:,} completion)"
            ),
        )
    st.html(phase_loop_html(state))


def render_plan(state: RunState) -> None:
    st.markdown("**Plan**")
    if not state.plan:
        st.caption("The agent hasn't made a plan yet.")
        return
    lines = []
    for step in state.plan:
        text = f"{step.index}. {escape_dollars(step.description)}"
        if step.status == "in_progress":
            text = f"**{text}**"
        elif step.status == "pending":
            text = f":gray[{text}]"
        elif step.status == "skipped":
            text = f":gray[{text} (skipped)]"
        lines.append(f"{STEP_MARK.get(step.status, '')} {text}")
    st.markdown("  \n".join(lines))


def event_label(event: TraceEvent) -> str:
    phase = PHASE_LABEL.get(event.phase, event.phase)
    if event.phase in {"guardrail", "approval"}:
        label = f"{phase}: {event.title}"
    else:
        label = f"Step {event.step}. {phase}: {event.title}"
    badge = STATUS_BADGE.get(event.status)
    return escape_dollars(f"{label} {badge}" if badge else label)


def render_event(event: TraceEvent, *, expanded: bool = False) -> None:
    with st.expander(event_label(event), icon=PHASE_ICON.get(event.phase), expanded=expanded):
        if event.detail:
            st.markdown(escape_dollars(event.detail))
        if event.tool_input:
            sql = event.tool_input.get("sql")
            if isinstance(sql, str):
                st.code(sql, language="sql", wrap_lines=True)
            else:
                st.code(json.dumps(event.tool_input, indent=2, default=str), language="json")
        if event.tool_output:
            st.code(event.tool_output, language="text", wrap_lines=True)
        if event.rows:
            frame = pd.DataFrame(event.rows)
            st.dataframe(
                frame, hide_index=True, width="stretch", height=min(36 * (len(frame) + 1) + 4, 330)
            )
        meta = []
        if event.tool:
            meta.append(f"Tool: {event.tool}")
        if event.usage:
            meta.append(
                f"{event.usage.total_tokens:,} tokens ({event.usage.prompt_tokens:,} prompt, "
                f"{event.usage.completion_tokens:,} completion)"
            )
        if event.duration_ms is not None:
            meta.append(f"{event.duration_ms:,} ms")
        if event.timestamp:
            meta.append(event.timestamp.astimezone().strftime("%H:%M:%S"))
        if meta:
            st.caption(". ".join(meta) + ".")


def render_trace(state: RunState, *, live: bool) -> None:
    st.markdown(f"**Trace** ({len(state.events)} events)")
    if not state.events:
        st.caption("Waiting for the first step…")
        return
    last = len(state.events) - 1
    for index, event in enumerate(state.events):
        render_event(event, expanded=live and index == last)


def trace_frame(state: RunState) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "step": e.step,
                "phase": PHASE_LABEL.get(e.phase, e.phase),
                "tool": e.tool or "",
                "what": e.title,
                "status": e.status,
                "tokens": e.usage.total_tokens if e.usage else 0,
                "ms": e.duration_ms,
            }
            for e in state.events
        ]
    )


def render_approval(backend: AgentBackend, state: RunState, live_key: str) -> None:
    pending = state.pending_approval
    if pending is None:
        return
    with st.container(key="approval-card"):
        st.markdown("#### Approve writing this file?")
        size = f"{pending.size_bytes / 1024:.1f} KB" if pending.size_bytes else "size unknown"
        st.markdown(
            f"The agent wants to call `{pending.tool}` to write **{escape_dollars(pending.target)}** "
            f"({size}). {escape_dollars(pending.reason or '')}"
        )
        if pending.preview:
            with st.container(height=340, border=True, key=f"report-preview-{state.run_id}"):
                st.markdown(escape_dollars(pending.preview))
        note = st.text_input(
            "Note for the run log (optional)",
            key=f"approval-comment-{pending.approval_id}",
            placeholder="Why you're approving or rejecting",
        )
        buttons = st.container(horizontal=True, gap="small")
        approve = buttons.button(
            "Approve and write file",
            type="primary",
            icon=":material/check:",
            key=f"approve-{pending.approval_id}",
        )
        reject = buttons.button(
            "Reject", icon=":material/close:", key=f"reject-{pending.approval_id}"
        )
    if not (approve or reject):
        return
    decision = ApprovalDecision(
        approval_id=pending.approval_id, approved=approve, note=note.strip() or None
    )
    try:
        backend.decide_approval(state.run_id, decision)
    except BackendError as exc:
        show_backend_error(exc, action="record your decision")
        return
    st.session_state[live_key] = True
    st.toast(
        "Approved. The agent is writing the file."
        if approve
        else "Rejected. The report won't be saved.",
        icon=":material/check:" if approve else ":material/close:",
    )
    st.rerun()


def render_report(state: RunState) -> None:
    if state.status in {"budget_exhausted", "step_limit"}:
        st.warning(
            "Partial report. The run stopped early at its "
            f"{'token budget' if state.status == 'budget_exhausted' else 'step limit'}, so this "
            "summarises only what was verified before stopping. Nothing was written to disk.",
            icon=":material/data_usage:",
        )
    elif state.status == "cancelled":
        st.info("The run was cancelled before it finished.", icon=":material/cancel:")
    elif state.report_path:
        st.success(f"Saved to {state.report_path} after your approval.", icon=":material/task:")
    elif state.status == "completed":
        st.info(
            "Not saved: the file write was rejected. The report is kept with this run only.",
            icon=":material/draft:",
        )
    elif state.status == "failed":
        st.error(state.error or "The run failed.", icon=":material/error:")

    if not state.report_markdown:
        st.caption("No report was produced.")
        return
    with st.container(border=True, key=f"report-body-{state.run_id}"):
        st.markdown(escape_dollars(state.report_markdown))
    downloads = st.container(horizontal=True, gap="small")
    downloads.download_button(
        "Download report (.md)",
        state.report_markdown,
        file_name=(state.report_path or f"run-{state.run_id}-report.md").split("/")[-1],
        mime="text/markdown",
        icon=":material/download:",
        key=f"dl-report-{state.run_id}",
    )
    downloads.download_button(
        "Download trace (.json)",
        json.dumps([e.model_dump(mode="json") for e in state.events], indent=2),
        file_name=f"run-{state.run_id}-trace.json",
        mime="application/json",
        icon=":material/download:",
        key=f"dl-trace-{state.run_id}",
    )


def render_run(backend: AgentBackend, state: RunState, live_key: str) -> None:
    header = st.container(horizontal=True, vertical_alignment="center", gap="small")
    header.markdown(f"### Run {state.run_id}")
    with header:
        run_status_badge(state.status)
    header.space("stretch")
    cancellable = state.is_active or state.status == "awaiting_approval"
    if cancellable and header.button(
        "Cancel run", icon=":material/stop_circle:", key=f"cancel-{state.run_id}"
    ):
        try:
            backend.cancel_run(state.run_id)
        except BackendError as exc:
            show_backend_error(exc, action="cancel the run")
        else:
            st.session_state[live_key] = False
            st.rerun()

    st.markdown(f"**Objective:** {escape_dollars(state.objective)}")
    timing = f"Started {fmt_datetime(state.created_at)}"
    if state.finished_at:
        timing += f", took {fmt_duration(state.created_at, state.finished_at)}"
    st.caption(f"{timing}. Dataset: {state.dataset_id}.")
    render_meters(state)

    if state.status == "awaiting_approval":
        render_approval(backend, state, live_key)

    if state.is_finished:
        report_tab, trace_tab, raw_tab = st.tabs(["Report", "Trace", "Raw run data"])
        with report_tab:
            render_report(state)
        with trace_tab:
            plan_col, trace_col = st.columns([1, 2], gap="large")
            with plan_col:
                render_plan(state)
            with trace_col:
                render_trace(state, live=False)
            st.dataframe(trace_frame(state), hide_index=True, width="stretch")
        with raw_tab:
            st.json(state.model_dump(mode="json"), expanded=1)
    else:
        plan_col, trace_col = st.columns([1, 2], gap="large")
        with plan_col:
            render_plan(state)
        with trace_col:
            render_trace(state, live=state.is_active)


def _run_panel(backend: AgentBackend, run_id: str, live_key: str) -> None:
    try:
        state = backend.get_run(run_id)
    except BackendError as exc:
        show_backend_error(exc, action="load the run")
        st.session_state[live_key] = False
        return
    render_run(backend, state, live_key)
    polling = st.session_state.get(live_key, False)
    if state.is_active and not polling:
        st.session_state[live_key] = True
        st.rerun()
    if polling and not state.is_active:
        st.session_state[live_key] = False
        st.rerun()


def live_run_panel(backend: AgentBackend, run_id: str, live_key: str) -> None:
    """Show a run, refreshing every second while it's active."""
    interval = POLL_SECONDS if st.session_state.get(live_key, False) else None
    st.fragment(_run_panel, run_every=interval)(backend, run_id, live_key)
