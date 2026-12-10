"""Backend interfaces and errors.

Pages talk to a `RagBackend` and an `AgentBackend`. Two implementations exist:
the HTTP clients in `ui.api.http_client` (for your FastAPI services) and the
in-process demo backends in `ui.demo` (so the UI runs with no backend at all).
To call your Python code directly instead of over HTTP, write a third class with
the same methods and return it from `ui.state`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from ui.api.models import (
    AgentEvalReport,
    ApprovalDecision,
    AskRequest,
    AskResponse,
    Dataset,
    DatasetSchema,
    Document,
    FilterOptions,
    Health,
    IndexStats,
    RagEvalReport,
    ReindexResult,
    RunRequest,
    RunState,
    RunSummary,
)


class BackendError(Exception):
    """The backend answered, but with an error (HTTP 4xx/5xx or a rejected request)."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class BackendUnavailable(BackendError):
    """The backend could not be reached (connection refused, DNS failure, timeout)."""


class ContractError(BackendError):
    """The backend answered with JSON that does not match the API contract."""


@dataclass(frozen=True)
class FilePayload:
    """A file selected in the UI, ready to send to a backend."""

    name: str
    data: bytes
    mime_type: str | None = None


@runtime_checkable
class RagBackend(Protocol):
    """Everything the knowledge assistant pages need from a backend."""

    def health(self) -> Health: ...

    def ask(self, request: AskRequest) -> AskResponse: ...

    def reset_session(self, session_id: str) -> None: ...

    def filter_options(self) -> FilterOptions: ...

    def list_documents(self) -> list[Document]: ...

    def upload_documents(
        self, files: list[FilePayload], *, product: str | None, version: str | None
    ) -> list[Document]: ...

    def delete_document(self, doc_id: str) -> None: ...

    def reindex(self, *, full: bool = False) -> ReindexResult: ...

    def index_stats(self) -> IndexStats: ...

    def run_eval(self, *, k: int = 5) -> RagEvalReport: ...

    def latest_eval(self) -> RagEvalReport | None: ...


@runtime_checkable
class AgentBackend(Protocol):
    """Everything the data agent pages need from a backend."""

    def health(self) -> Health: ...

    def list_datasets(self) -> list[Dataset]: ...

    def upload_dataset(self, file: FilePayload) -> Dataset: ...

    def dataset_schema(self, dataset_id: str) -> DatasetSchema: ...

    def start_run(self, request: RunRequest) -> RunState: ...

    def get_run(self, run_id: str) -> RunState: ...

    def list_runs(self) -> list[RunSummary]: ...

    def decide_approval(self, run_id: str, decision: ApprovalDecision) -> RunState: ...

    def cancel_run(self, run_id: str) -> RunState: ...

    def run_eval(self) -> AgentEvalReport: ...

    def latest_eval(self) -> AgentEvalReport | None: ...
