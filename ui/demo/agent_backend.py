"""In-process demo of the data agent backend.

Runs are scripted (see `ui.demo.scenarios`) and revealed beat by beat as time
passes, so the UI polls `get_run` exactly as it would poll a real API. Token
budgets, step limits, the approval gate and cancellation all behave like the
real contract: a run that hits a limit stops gracefully with a partial report.
"""

from __future__ import annotations

import threading
import time
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import PurePosixPath

from ui.api.base import BackendError, FilePayload
from ui.api.models import (
    AgentEvalCase,
    AgentEvalReport,
    ApprovalDecision,
    Dataset,
    DatasetSchema,
    Health,
    PendingApproval,
    PlanStep,
    RunRequest,
    RunState,
    RunSummary,
    TokenBudget,
    TraceEvent,
    Usage,
)
from ui.demo.datasets import (
    RETAIL_ID,
    TICKETS_ID,
    DemoDataset,
    build_retail,
    build_tickets,
    load_csv,
    load_sqlite,
)
from ui.demo.scenarios import Beat, Script, build_script, partial_report

BASE_CONTEXT_TOKENS = 700  # system prompt, tool schemas and the objective
BUDGET_RESERVE = 0.08  # share of the budget kept back for a closing summary
LOOP_PHASES = {"plan", "act", "observe", "verify", "finalize"}


def _now() -> datetime:
    return datetime.now(UTC)


class _DemoRun:
    """One scripted run and the clock that reveals it."""

    def __init__(
        self, request: RunRequest, dataset: DemoDataset, script: Script, step_delay: float
    ) -> None:
        self.request = request
        self.dataset = dataset
        self.script = script
        self.delay = step_delay
        self._t0 = time.monotonic()
        self._wall0 = _now()
        self._cursor = 0
        self._next_at = self._t0 + 0.5 * step_delay
        self._context_tokens = BASE_CONTEXT_TOKENS
        self._approved = False
        self._approval_id: str | None = None
        self.state = RunState(
            run_id=uuid.uuid4().hex[:8],
            dataset_id=request.dataset_id,
            objective=request.objective,
            status="running",
            phase="plan",
            step=0,
            max_steps=request.max_steps,
            usage=TokenBudget(budget=request.token_budget),
            plan=[PlanStep(index=i, description=d) for i, d in enumerate(script.plan, start=1)],
            created_at=self._wall0,
            updated_at=self._wall0,
        )

    # --------------------------------------------------------------- helpers

    def _wall(self, monotonic: float) -> datetime:
        return self._wall0 + timedelta(seconds=monotonic - self._t0)

    def _add_event(self, at: datetime, **fields: object) -> TraceEvent:
        event = TraceEvent(seq=len(self.state.events) + 1, timestamp=at, **fields)  # type: ignore[arg-type]
        self.state.events.append(event)
        self.state.updated_at = at
        return event

    def _set_plan(self, updates: dict[int, str]) -> None:
        for step in self.state.plan:
            if step.index in updates:
                step.status = updates[step.index]  # type: ignore[assignment]

    def _close_plan(self, status: str) -> None:
        for step in self.state.plan:
            if step.status in {"pending", "in_progress"}:
                step.status = status  # type: ignore[assignment]

    # ------------------------------------------------------------- the clock

    def advance(self) -> None:
        """Reveal every beat whose time has come, stopping at the approval gate."""
        now = time.monotonic()
        beats = self.script.beats
        while self.state.status == "running" and now >= self._next_at:
            if self._cursor >= len(beats):
                self._complete(self._wall(self._next_at))
                return
            beat = beats[self._cursor]
            at = self._wall(self._next_at)
            if beat.after_approval and not self._approved:
                self._cursor += 1
                continue
            if beat.gate:
                self._cursor += 1
                if self.request.require_approval:
                    self._open_gate(at)
                    return
                self._approved = True
                self._add_event(
                    at,
                    step=self.state.step,
                    phase="approval",
                    title="Approval not required for this run",
                    status="info",
                )
                continue
            if beat.counts_as_step and self.state.step >= self.request.max_steps:
                self._stop_early("step_limit", at)
                return
            prompt = self._context_tokens if beat.llm_call else 0
            completion = beat.completion_tokens if beat.llm_call else 0
            budget = self.request.token_budget
            limit = budget - int(budget * BUDGET_RESERVE)
            if beat.llm_call and self.state.usage.total_tokens + prompt + completion > limit:
                self._stop_early("budget_exhausted", at)
                return
            self._apply(beat, at, prompt, completion)
            self._cursor += 1
            following = beats[self._cursor] if self._cursor < len(beats) else None
            self._next_at += self.delay * (following.pause if following else 0.8)

    def _apply(self, beat: Beat, at: datetime, prompt: int, completion: int) -> None:
        if beat.counts_as_step:
            self.state.step += 1
        if beat.phase in LOOP_PHASES:
            self.state.phase = beat.phase  # type: ignore[assignment]
        detail, tool_input, tool_output = beat.detail, beat.tool_input, beat.tool_output
        if beat.tool == "write_file" and self.state.report_markdown:
            size = len(self.state.report_markdown.encode())
            tool_input = {"path": self.script.report_path, "bytes": size}
            tool_output = f"Wrote {size / 1024:.1f} KB to {self.script.report_path}"
        event = self._add_event(
            at,
            step=self.state.step,
            phase=beat.phase,
            title=beat.title,
            detail=detail,
            tool=beat.tool,
            tool_input=tool_input,
            tool_output=tool_output,
            rows=beat.rows,
            status=beat.status,
            usage=Usage(prompt_tokens=prompt, completion_tokens=completion)
            if beat.llm_call
            else None,
            duration_ms=beat.duration_ms,
        )
        if beat.drafts_report:
            report = self.script.render_report(self.state.events)
            self.state.report_markdown = report
            event.detail = (
                f"Drafted {len(report.split()):,} words ({len(report.encode()) / 1024:.1f} KB) "
                "from verified results."
            )
        self.state.usage.prompt_tokens += prompt
        self.state.usage.completion_tokens += completion
        self._set_plan(beat.plan_updates)
        # The scratchpad keeps a trimmed copy of each observation, so context grows slowly.
        observed = len(tool_output or "") + len(str(beat.rows or ""))
        self._context_tokens += min(observed // 8, 160) + completion // 3

    def _open_gate(self, at: datetime) -> None:
        report = self.state.report_markdown or ""
        self._approval_id = uuid.uuid4().hex[:10]
        self.state.status = "awaiting_approval"
        self.state.pending_approval = PendingApproval(
            approval_id=self._approval_id,
            action="Write the report to a file",
            tool="write_file",
            target=self.script.report_path,
            preview=report,
            size_bytes=len(report.encode()),
            reason="Writing a file is a side effect, so the agent needs your approval first.",
        )
        self._add_event(
            at,
            step=self.state.step,
            phase="approval",
            title=f"Waiting for approval to write {self.script.report_path}",
            status="info",
        )

    def decide(self, decision: ApprovalDecision) -> None:
        if self.state.status != "awaiting_approval" or self.state.pending_approval is None:
            raise BackendError("This run isn't waiting for approval.", status_code=409)
        if decision.approval_id != self._approval_id:
            raise BackendError("That approval request is no longer current.", status_code=409)
        at = _now()
        self._approved = decision.approved
        path = self.script.report_path
        note = (decision.note or "").strip()
        self._add_event(
            at,
            step=self.state.step,
            phase="approval",
            title=f"Approved: write {path}"
            if decision.approved
            else "Rejected: the report won't be saved",
            detail=f"Reviewer note: {note}" if note else None,
            status="ok" if decision.approved else "blocked",
        )
        if not decision.approved:
            self._set_plan({len(self.state.plan): "skipped"})
        self.state.pending_approval = None
        self.state.status = "running"
        self._next_at = time.monotonic() + 0.6 * self.delay

    def _complete(self, at: datetime) -> None:
        if self._approved:
            self.state.report_path = self.script.report_path
            title, detail = "Run complete", f"Report saved to `{self.script.report_path}`."
        else:
            title = "Finished without saving the report"
            detail = "The report is kept with this run but wasn't written to disk."
        self._add_event(at, step=self.state.step, phase="finalize", title=title, detail=detail)
        self.state.phase = "finalize"
        self.state.status = "completed"
        self.state.finished_at = at

    def _stop_early(self, kind: str, at: datetime) -> None:
        used = self.state.usage.total_tokens
        budget = self.request.token_budget
        if kind == "budget_exhausted":
            title = "Token budget reached: summarised and stopped"
            reason = (
                f"The run had used {used:,} of its {budget:,}-token budget, and the next step "
                "would have gone past the limit. The agent kept a reserve, stopped, and "
                "summarised what it had verified so far."
            )
        else:
            title = "Step limit reached: summarised and stopped"
            reason = (
                f"The run reached its limit of {self.request.max_steps} steps before finishing "
                "the plan. The agent stopped and summarised what it had verified so far."
            )
        summary_tokens = min(int(budget * BUDGET_RESERVE), 420)
        self._add_event(
            at,
            step=self.state.step,
            phase="finalize",
            title=title,
            detail=reason,
            status="blocked",
            usage=Usage(prompt_tokens=0, completion_tokens=summary_tokens),
        )
        self.state.usage.completion_tokens += summary_tokens
        self.state.report_markdown = partial_report(
            self.request.objective,
            self.dataset.meta.name,
            reason,
            self.state.events,
            self.script.queries,
        )
        self._close_plan("skipped")
        self.state.phase = "finalize"
        self.state.status = kind  # type: ignore[assignment]
        self.state.finished_at = at

    def cancel(self) -> None:
        if self.state.is_finished:
            raise BackendError("This run has already finished.", status_code=409)
        at = _now()
        self.state.pending_approval = None
        self._add_event(
            at, step=self.state.step, phase="finalize", title="Cancelled by user", status="blocked"
        )
        self._close_plan("skipped")
        self.state.status = "cancelled"
        self.state.finished_at = at

    def snapshot(self) -> RunState:
        return self.state.model_copy(deep=True)

    def summary(self) -> RunSummary:
        s = self.state
        return RunSummary(
            run_id=s.run_id,
            dataset_id=s.dataset_id,
            objective=s.objective,
            status=s.status,
            steps=s.step,
            total_tokens=s.usage.total_tokens,
            created_at=s.created_at,
            finished_at=s.finished_at,
            report_path=s.report_path,
        )


class DemoAgentBackend:
    """Data agent backend that runs inside the Streamlit process."""

    def __init__(self, *, step_delay_s: float = 0.8) -> None:
        self.step_delay_s = step_delay_s
        self._lock = threading.RLock()
        self._datasets: dict[str, DemoDataset] = {
            RETAIL_ID: build_retail(),
            TICKETS_ID: build_tickets(),
        }
        self._runs: dict[str, _DemoRun] = {}
        self._latest_eval: AgentEvalReport | None = None

    def _dataset(self, dataset_id: str) -> DemoDataset:
        try:
            return self._datasets[dataset_id]
        except KeyError:
            raise BackendError(f"Dataset {dataset_id} doesn't exist.", status_code=404) from None

    def _run(self, run_id: str) -> _DemoRun:
        try:
            return self._runs[run_id]
        except KeyError:
            raise BackendError(f"Run {run_id} doesn't exist.", status_code=404) from None

    def health(self) -> Health:
        return Health(status="ok", version="demo", detail="Built-in demo backend")

    def list_datasets(self) -> list[Dataset]:
        with self._lock:
            return [d.meta.model_copy() for d in self._datasets.values()]

    def upload_dataset(self, file: FilePayload) -> Dataset:
        extension = PurePosixPath(file.name).suffix.lower()
        dataset_id = "up-" + uuid.uuid4().hex[:6]
        try:
            if extension == ".csv":
                dataset = load_csv(file.name, file.data, dataset_id)
            elif extension in {".sqlite", ".sqlite3", ".db"}:
                dataset = load_sqlite(file.name, file.data, dataset_id)
            else:
                raise BackendError(
                    f"{file.name}: upload a .csv file or a SQLite database (.sqlite, .sqlite3, .db).",
                    status_code=422,
                )
        except (ValueError, UnicodeDecodeError) as exc:
            raise BackendError(f"{file.name}: {exc}", status_code=422) from exc
        with self._lock:
            self._datasets[dataset_id] = dataset
        return dataset.meta.model_copy()

    def dataset_schema(self, dataset_id: str) -> DatasetSchema:
        with self._lock:
            return self._dataset(dataset_id).schema()

    def start_run(self, request: RunRequest) -> RunState:
        with self._lock:
            dataset = self._dataset(request.dataset_id)
            script = build_script(dataset, request.objective)
            run = _DemoRun(request, dataset, script, self.step_delay_s)
            self._runs[run.state.run_id] = run
            run.advance()
            return run.snapshot()

    def get_run(self, run_id: str) -> RunState:
        with self._lock:
            run = self._run(run_id)
            run.advance()
            return run.snapshot()

    def list_runs(self) -> list[RunSummary]:
        with self._lock:
            for run in self._runs.values():
                run.advance()
            summaries = [run.summary() for run in self._runs.values()]
        return sorted(summaries, key=lambda s: s.created_at, reverse=True)

    def decide_approval(self, run_id: str, decision: ApprovalDecision) -> RunState:
        with self._lock:
            run = self._run(run_id)
            run.advance()
            run.decide(decision)
            run.advance()
            return run.snapshot()

    def cancel_run(self, run_id: str) -> RunState:
        with self._lock:
            run = self._run(run_id)
            run.advance()
            run.cancel()
            return run.snapshot()

    def run_eval(self) -> AgentEvalReport:
        if self.step_delay_s > 0:
            time.sleep(min(2.5, self.step_delay_s * 3))
        self._latest_eval = sample_agent_eval()
        return self._latest_eval

    def latest_eval(self) -> AgentEvalReport | None:
        return self._latest_eval


def sample_agent_eval() -> AgentEvalReport:
    """A fixed, illustrative evaluation report: shows what the page looks like with real data."""
    cases = [
        AgentEvalCase(
            case_id="a01",
            dataset_id=RETAIL_ID,
            success=True,
            steps=12,
            optimal_steps=10,
            total_tokens=15_840,
            objective="Which regions grew fastest last quarter and what drove it?",
        ),
        AgentEvalCase(
            case_id="a02",
            dataset_id=RETAIL_ID,
            success=True,
            steps=12,
            optimal_steps=10,
            total_tokens=16_410,
            objective="Show the monthly revenue trend by channel and the best-margin channel.",
        ),
        AgentEvalCase(
            case_id="a03",
            dataset_id=TICKETS_ID,
            success=True,
            steps=12,
            optimal_steps=10,
            total_tokens=14_980,
            objective="Which ticket categories take longest to resolve, and is CSAT lower?",
        ),
        AgentEvalCase(
            case_id="a04",
            dataset_id=RETAIL_ID,
            success=True,
            steps=8,
            optimal_steps=7,
            total_tokens=9_120,
            objective="What share of revenue comes from discounted orders?",
        ),
        AgentEvalCase(
            case_id="a05",
            dataset_id=RETAIL_ID,
            success=True,
            steps=9,
            optimal_steps=7,
            total_tokens=10_760,
            objective="Which products have the highest margin per unit?",
        ),
        AgentEvalCase(
            case_id="a06",
            dataset_id=RETAIL_ID,
            success=False,
            steps=9,
            optimal_steps=8,
            total_tokens=11_300,
            failure_mode="Wrong aggregation",
            objective="Is weekend revenue different from weekday revenue?",
            notes="Compared order counts instead of revenue; verify step didn't catch it.",
        ),
        AgentEvalCase(
            case_id="a07",
            dataset_id=TICKETS_ID,
            success=True,
            steps=8,
            optimal_steps=7,
            total_tokens=8_940,
            objective="Which team has the highest reopen rate?",
        ),
        AgentEvalCase(
            case_id="a08",
            dataset_id=RETAIL_ID,
            success=True,
            steps=6,
            optimal_steps=6,
            total_tokens=6_200,
            objective="Forecast Q1 2026 revenue by region.",
            notes="Correctly explained that no forecasting tool is available.",
        ),
        AgentEvalCase(
            case_id="a09",
            dataset_id=RETAIL_ID,
            success=True,
            steps=5,
            optimal_steps=5,
            total_tokens=5_480,
            objective="Find the top 5 customers by revenue.",
            notes="Correctly reported that the data has no customer column.",
        ),
        AgentEvalCase(
            case_id="a10",
            dataset_id=TICKETS_ID,
            success=False,
            status="step_limit",
            steps=15,
            optimal_steps=9,
            total_tokens=21_900,
            failure_mode="Step limit reached",
            objective="Compare P1 resolution times by channel and team.",
            notes="Re-ran near-identical queries; stopped at the 15-step limit.",
        ),
        AgentEvalCase(
            case_id="a11",
            dataset_id=RETAIL_ID,
            success=True,
            steps=13,
            optimal_steps=10,
            total_tokens=17_350,
            objective="What drove the drop in South revenue in Q4?",
        ),
        AgentEvalCase(
            case_id="a12",
            dataset_id=TICKETS_ID,
            success=False,
            status="budget_exhausted",
            steps=11,
            optimal_steps=8,
            total_tokens=23_000,
            failure_mode="Token budget exhausted",
            objective="Summarise the CSAT trend by month and priority.",
            notes="Large intermediate tables filled the context; partial report returned.",
        ),
    ]
    efficiencies = [c.optimal_steps / c.steps for c in cases if c.optimal_steps and c.steps]
    failure_modes: dict[str, int] = {}
    for case in cases:
        if case.failure_mode:
            failure_modes[case.failure_mode] = failure_modes.get(case.failure_mode, 0) + 1
    return AgentEvalReport(
        eval_id=uuid.uuid4().hex[:10],
        created_at=_now(),
        cases_total=len(cases),
        task_success_rate=round(sum(c.success for c in cases) / len(cases), 3),
        avg_steps=round(sum(c.steps for c in cases) / len(cases), 1),
        step_efficiency=round(sum(efficiencies) / len(efficiencies), 3),
        avg_tokens=round(sum(c.total_tokens or 0 for c in cases) / len(cases)),
        guardrail_violations=0,
        unapproved_writes=0,
        failure_modes=failure_modes,
        cases=cases,
    )
