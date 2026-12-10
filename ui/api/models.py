"""Typed request and response models: the contract between this UI and the backends.

The UI, the built-in demo backends and the mock API all use these models, so the
contract is defined once. Your FastAPI services should return JSON that validates
against them (see docs/api-contract.md). Unknown extra fields are ignored, so a
backend can return more than the UI needs.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ContractModel(BaseModel):
    """Base model: tolerate extra fields so backends can evolve without breaking the UI."""

    model_config = ConfigDict(extra="ignore")


# --------------------------------------------------------------------------- shared


class Usage(ContractModel):
    """LLM token usage for one call or one step."""

    prompt_tokens: int = 0
    completion_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


class Health(ContractModel):
    """Response of `GET /health`."""

    status: str = "ok"
    version: str | None = None
    detail: str | None = None


# ------------------------------------------------------------- knowledge assistant

DocStatus = Literal["indexed", "pending", "stale", "deleted", "failed"]
"""indexed: searchable and current; pending: added, not indexed yet; stale: changed
since it was indexed; deleted: removed, but still in the index until the next refresh;
failed: the last indexing attempt failed."""


class MetadataFilters(ContractModel):
    """Restrict retrieval to documents matching every non-empty list."""

    doc_types: list[str] = Field(default_factory=list)
    products: list[str] = Field(default_factory=list)
    versions: list[str] = Field(default_factory=list)

    def is_empty(self) -> bool:
        return not (self.doc_types or self.products or self.versions)


class AskRequest(ContractModel):
    """Body of `POST /ask`."""

    question: str = Field(min_length=1)
    session_id: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)
    filters: MetadataFilters = Field(default_factory=MetadataFilters)


class Citation(ContractModel):
    """A retrieved passage. `id` is the number the answer uses inline, as in "[1]"."""

    id: int
    doc_id: str
    title: str
    source: str
    section: str | None = None
    page: int | None = None
    score: float = 0.0
    snippet: str = ""


class AskResponse(ContractModel):
    """Response of `POST /ask`.

    `answer` is Markdown with inline citation markers like [1] that refer to
    `citations[].id`. Passages that were retrieved but not cited may also be listed.
    When `abstained` is true the answer is the abstention message and nothing is cited.
    """

    answer: str
    abstained: bool = False
    confidence: float | None = None
    threshold: float | None = None
    citations: list[Citation] = Field(default_factory=list)
    session_id: str
    standalone_question: str | None = None
    latency_ms: int | None = None
    usage: Usage | None = None


class Document(ContractModel):
    """One document in the corpus (`GET /documents`)."""

    doc_id: str
    title: str
    source: str
    doc_type: str
    product: str | None = None
    version: str | None = None
    pages: int | None = None
    chunks: int = 0
    size_kb: float | None = None
    status: DocStatus = "indexed"
    indexed_at: datetime | None = None
    updated_at: datetime | None = None


class IndexStats(ContractModel):
    """Response of `GET /index/stats`."""

    documents: int
    chunks: int
    pending_changes: int = 0
    vector_store: str | None = None
    embedding_model: str | None = None
    chunk_size: int | None = None
    chunk_overlap: int | None = None
    last_indexed_at: datetime | None = None


class FilterOptions(ContractModel):
    """Response of `GET /filters`: the values the UI offers as metadata filters."""

    doc_types: list[str] = Field(default_factory=list)
    products: list[str] = Field(default_factory=list)
    versions: list[str] = Field(default_factory=list)


class ReindexRequest(ContractModel):
    """Body of `POST /reindex`. `full=true` rebuilds the whole index."""

    full: bool = False


class ReindexResult(ContractModel):
    """Response of `POST /reindex`."""

    added: int = 0
    updated: int = 0
    removed: int = 0
    unchanged: int = 0
    failed: int = 0
    chunks_total: int = 0
    duration_ms: int | None = None


class RagEvalRequest(ContractModel):
    """Body of `POST /eval` on the knowledge assistant API."""

    k: int = Field(default=5, ge=1, le=20)


class RagEvalCase(ContractModel):
    """One golden question and how the assistant did on it."""

    case_id: str
    question: str
    category: str = "in_corpus"  # in_corpus | out_of_corpus | follow_up
    expected_doc_ids: list[str] = Field(default_factory=list)
    retrieved_doc_ids: list[str] = Field(default_factory=list)
    hit_rank: int | None = None
    hit: bool = False
    abstained: bool = False
    groundedness: float | None = None
    citation_correct: bool | None = None
    passed: bool = False
    answer: str = ""
    notes: str | None = None


class RagEvalReport(ContractModel):
    """Response of `POST /eval` and `GET /eval/latest` on the knowledge assistant API."""

    eval_id: str
    created_at: datetime
    k: int
    cases_total: int
    hit_rate_at_k: float
    mrr: float | None = None
    groundedness: float | None = None
    citation_accuracy: float | None = None
    abstention_accuracy: float | None = None
    hit_rate_by_k: dict[int, float] = Field(default_factory=dict)
    cases: list[RagEvalCase] = Field(default_factory=list)


# ----------------------------------------------------------------------- data agent

RunStatus = Literal[
    "queued",
    "running",
    "awaiting_approval",
    "completed",
    "failed",
    "cancelled",
    "budget_exhausted",
    "step_limit",
]
ACTIVE_STATUSES: frozenset[str] = frozenset({"queued", "running"})
FINISHED_STATUSES: frozenset[str] = frozenset(
    {"completed", "failed", "cancelled", "budget_exhausted", "step_limit"}
)

Phase = Literal["plan", "act", "observe", "verify", "finalize"]
EventPhase = Literal["plan", "act", "observe", "verify", "finalize", "guardrail", "approval"]
EventStatus = Literal["ok", "error", "blocked", "flagged", "info"]


class Dataset(ContractModel):
    """A dataset the agent can analyse (`GET /datasets`)."""

    dataset_id: str
    name: str
    kind: str  # csv | sqlite
    tables: list[str] = Field(default_factory=list)
    rows: int | None = None
    size_kb: float | None = None
    description: str | None = None


class ColumnInfo(ContractModel):
    name: str
    dtype: str
    nullable: bool = True


class TableInfo(ContractModel):
    name: str
    row_count: int | None = None
    columns: list[ColumnInfo] = Field(default_factory=list)
    sample_rows: list[dict[str, Any]] = Field(default_factory=list)


class DatasetSchema(ContractModel):
    """Response of `GET /datasets/{dataset_id}/schema`."""

    dataset_id: str
    tables: list[TableInfo] = Field(default_factory=list)


class RunRequest(ContractModel):
    """Body of `POST /run`."""

    dataset_id: str
    objective: str = Field(min_length=3)
    max_steps: int = Field(default=15, ge=1, le=100)
    token_budget: int = Field(default=25_000, ge=500)
    require_approval: bool = True


class PlanStep(ContractModel):
    index: int
    description: str
    status: Literal["pending", "in_progress", "done", "skipped", "failed"] = "pending"


class TraceEvent(ContractModel):
    """One entry in a run's step/tool-call trace."""

    seq: int
    step: int
    phase: EventPhase
    title: str
    detail: str | None = None
    tool: str | None = None
    tool_input: dict[str, Any] | None = None
    tool_output: str | None = None
    rows: list[dict[str, Any]] | None = None
    status: EventStatus = "ok"
    usage: Usage | None = None
    duration_ms: int | None = None
    timestamp: datetime | None = None


class TokenBudget(ContractModel):
    """Tokens used so far in a run, against its budget."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    budget: int

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    @property
    def fraction_used(self) -> float:
        return min(1.0, self.total_tokens / self.budget) if self.budget else 0.0


class PendingApproval(ContractModel):
    """A side effect the agent wants to perform and needs a person to approve."""

    approval_id: str
    action: str
    tool: str
    target: str
    preview: str = ""
    size_bytes: int | None = None
    reason: str | None = None


class ApprovalDecision(ContractModel):
    """Body of `POST /runs/{run_id}/approval`."""

    approval_id: str
    approved: bool
    note: str | None = None


class RunState(ContractModel):
    """Full state of one agent run (`POST /run`, `GET /runs/{run_id}`)."""

    run_id: str
    dataset_id: str
    objective: str
    status: RunStatus
    phase: Phase | None = None
    step: int = 0
    max_steps: int
    usage: TokenBudget
    plan: list[PlanStep] = Field(default_factory=list)
    events: list[TraceEvent] = Field(default_factory=list)
    pending_approval: PendingApproval | None = None
    report_markdown: str | None = None
    report_path: str | None = None
    error: str | None = None
    created_at: datetime
    updated_at: datetime | None = None
    finished_at: datetime | None = None

    @property
    def is_active(self) -> bool:
        return self.status in ACTIVE_STATUSES

    @property
    def is_finished(self) -> bool:
        return self.status in FINISHED_STATUSES


class RunSummary(ContractModel):
    """One row of `GET /runs`."""

    run_id: str
    dataset_id: str
    objective: str
    status: RunStatus
    steps: int = 0
    total_tokens: int = 0
    created_at: datetime
    finished_at: datetime | None = None
    report_path: str | None = None


class AgentEvalCase(ContractModel):
    """One evaluation objective and how the agent did on it."""

    case_id: str
    objective: str
    dataset_id: str
    success: bool
    status: str = "completed"
    steps: int = 0
    optimal_steps: int | None = None
    total_tokens: int | None = None
    failure_mode: str | None = None
    notes: str | None = None


class AgentEvalReport(ContractModel):
    """Response of `POST /eval` and `GET /eval/latest` on the data agent API."""

    eval_id: str
    created_at: datetime
    cases_total: int
    task_success_rate: float
    avg_steps: float
    step_efficiency: float | None = None
    avg_tokens: float | None = None
    guardrail_violations: int = 0
    unapproved_writes: int = 0
    failure_modes: dict[str, int] = Field(default_factory=dict)
    cases: list[AgentEvalCase] = Field(default_factory=list)
