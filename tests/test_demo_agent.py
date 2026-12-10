"""The demo data agent: plan/act/observe/verify runs, guardrails and limits."""

import sqlite3

import pytest

from ui.api.base import BackendError, FilePayload
from ui.api.models import ApprovalDecision, RunRequest
from ui.demo.datasets import RETAIL_ID, TICKETS_ID
from ui.demo.sql_guard import ReadOnlyViolation

REGIONS = "Which regions grew fastest last quarter and what drove it?"


def start(agent, objective=REGIONS, dataset=RETAIL_ID, **kwargs):
    state = agent.start_run(RunRequest(dataset_id=dataset, objective=objective, **kwargs))
    return agent.get_run(state.run_id)


def approve(agent, state, approved=True):
    decision = ApprovalDecision(approval_id=state.pending_approval.approval_id, approved=approved)
    agent.decide_approval(state.run_id, decision)
    return agent.get_run(state.run_id)


def test_run_pauses_for_approval_before_writing(agent):
    state = start(agent)
    assert state.status == "awaiting_approval"
    assert state.pending_approval.tool == "write_file"
    assert state.report_path is None
    assert not any(e.tool == "write_file" for e in state.events)
    phases = {e.phase for e in state.events}
    assert {"plan", "act", "observe", "verify", "finalize"} <= phases


def test_approved_run_writes_report_with_supported_numbers(agent):
    state = approve(agent, start(agent))
    assert state.status == "completed"
    assert state.report_path == "reports/regional-growth-q4-2025.md"
    assert all(step.status == "done" for step in state.plan)

    dataset = agent._datasets[RETAIL_ID]
    rows = dataset.query(
        "SELECT region, SUM(CASE WHEN order_date >= '2025-10-01' THEN units * unit_price * "
        "(1 - discount) END) / SUM(CASE WHEN order_date BETWEEN '2025-07-01' AND '2025-09-30' "
        "THEN units * unit_price * (1 - discount) END) AS ratio FROM orders GROUP BY region "
        "ORDER BY ratio DESC LIMIT 1"
    )
    assert f"**{rows[0]['region']} grew fastest**" in state.report_markdown
    assert "```sql" in state.report_markdown  # exact queries are included
    assert "## Step trace" in state.report_markdown


def test_trace_shows_self_correction_and_injection_defence(agent):
    state = start(agent)
    statuses = [(e.phase, e.status) for e in state.events]
    assert ("act", "error") in statuses  # the first query fails
    assert ("guardrail", "flagged") in statuses  # the order note is ignored
    assert state.usage.total_tokens == sum(e.usage.total_tokens for e in state.events if e.usage)


def test_rejected_write_completes_without_a_file(agent):
    state = approve(agent, start(agent), approved=False)
    assert state.status == "completed"
    assert state.report_path is None
    assert state.plan[-1].status == "skipped"
    assert any(e.phase == "approval" and e.status == "blocked" for e in state.events)


def test_token_budget_stops_gracefully_with_partial_report(agent):
    state = start(agent, token_budget=6000)
    assert state.status == "budget_exhausted"
    assert state.usage.total_tokens <= 6000
    assert state.report_markdown.startswith("# Partial report")
    assert state.report_path is None


def test_step_limit_stops_the_loop(agent):
    state = start(agent, max_steps=4)
    assert state.status == "step_limit"
    assert state.step <= 4


def test_read_only_guard_blocks_writes_in_tool_and_connection(agent):
    dataset = agent._datasets[RETAIL_ID]
    with pytest.raises(ReadOnlyViolation):
        dataset.query("DELETE FROM orders")
    with pytest.raises(sqlite3.OperationalError):
        dataset.conn.execute("DELETE FROM orders")  # second line of defence


def test_channel_scenario_records_blocked_write_attempt(agent):
    state = start(agent, objective="Which channel has the best margin?")
    assert any(e.status == "blocked" and e.tool == "run_sql" for e in state.events)


def test_ticket_scenario_reports_the_slowest_category(agent):
    state = approve(
        agent,
        start(
            agent,
            objective="Which ticket categories take longest to "
            "resolve, and is CSAT lower for them?",
            dataset=TICKETS_ID,
        ),
    )
    assert state.status == "completed"
    assert "Integrations tickets take longest" in state.report_markdown


def test_uploaded_csv_runs_a_generic_profile(agent):
    csv = b"team,region,amount\nA,North,10\nB,South,20\nA,South,5\nC,North,7\n"
    dataset = agent.upload_dataset(FilePayload("sales.csv", csv))
    schema = agent.dataset_schema(dataset.dataset_id)
    assert schema.tables[0].row_count == 4
    state = approve(
        agent, start(agent, objective="Profile this dataset.", dataset=dataset.dataset_id)
    )
    assert state.status == "completed"
    assert "Dataset profile" in state.report_markdown


def test_bad_upload_and_unknown_ids_raise_backend_errors(agent):
    with pytest.raises(BackendError) as excinfo:
        agent.upload_dataset(FilePayload("notes.txt", b"hello"))
    assert excinfo.value.status_code == 422
    with pytest.raises(BackendError) as excinfo:
        agent.get_run("missing")
    assert excinfo.value.status_code == 404


def test_cancel_and_stale_approval(agent):
    state = start(agent)
    old_id = state.pending_approval.approval_id
    cancelled = agent.cancel_run(state.run_id)
    assert cancelled.status == "cancelled"
    with pytest.raises(BackendError):
        agent.decide_approval(state.run_id, ApprovalDecision(approval_id=old_id, approved=True))


def test_sample_evaluation_has_enough_objectives(agent):
    report = agent.run_eval()
    assert report.cases_total >= 10
    assert 0 < report.task_success_rate <= 1
    assert report.unapproved_writes == 0
    assert sum(report.failure_modes.values()) == sum(not c.success for c in report.cases)
