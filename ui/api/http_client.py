"""HTTP clients for the knowledge assistant and data agent FastAPI services.

Endpoints and payloads are documented in docs/api-contract.md. Every response is
validated against `ui.api.models`, so a backend that drifts from the contract
produces a clear `ContractError` instead of a confusing crash in a page.
"""

from __future__ import annotations

from typing import Any, TypeVar

import httpx
from pydantic import BaseModel, TypeAdapter, ValidationError

from ui.api.base import BackendError, BackendUnavailable, ContractError, FilePayload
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
    RagEvalRequest,
    ReindexRequest,
    ReindexResult,
    RunRequest,
    RunState,
    RunSummary,
)

T = TypeVar("T")

# Evaluation and re-indexing can take minutes on a real corpus.
LONG_TIMEOUT_S = 600.0


def _describe_validation_error(exc: ValidationError, limit: int = 3) -> str:
    parts = []
    for err in exc.errors()[:limit]:
        location = ".".join(str(p) for p in err["loc"]) or "(root)"
        parts.append(f"{location}: {err['msg']}")
    more = len(exc.errors()) - limit
    if more > 0:
        parts.append(f"and {more} more")
    return "; ".join(parts)


def _error_detail(response: httpx.Response) -> str:
    try:
        body = response.json()
    except ValueError:
        return response.text[:300] or response.reason_phrase
    if isinstance(body, dict) and "detail" in body:
        detail = body["detail"]
        return detail if isinstance(detail, str) else str(detail)[:300]
    return str(body)[:300]


class _HttpBackend:
    """Shared request, error and validation handling."""

    service_name = "API"

    def __init__(
        self,
        base_url: str,
        *,
        timeout_s: float = 30.0,
        api_token: str | None = None,
        client: httpx.Client | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_s = timeout_s
        headers = {"Accept": "application/json"}
        if api_token:
            headers["Authorization"] = f"Bearer {api_token}"
        if client is None:
            client = httpx.Client(base_url=self.base_url, timeout=timeout_s, headers=headers)
        else:
            client.headers.update(headers)
        self._client = client

    def close(self) -> None:
        self._client.close()

    def _request(
        self,
        method: str,
        path: str,
        *,
        timeout_s: float | None = None,
        **kwargs: Any,
    ) -> httpx.Response:
        timeout = timeout_s or self.timeout_s
        try:
            response = self._client.request(method, path, timeout=timeout, **kwargs)
        except httpx.ConnectError as exc:
            raise BackendUnavailable(
                f"Couldn't connect to the {self.service_name} at {self.base_url}. "
                "Check that it's running, or switch to demo data in Backend settings."
            ) from exc
        except httpx.TimeoutException as exc:
            raise BackendUnavailable(
                f"The {self.service_name} at {self.base_url} didn't answer {method} {path} "
                f"within {timeout:.0f} seconds."
            ) from exc
        except httpx.HTTPError as exc:
            raise BackendUnavailable(f"Request to the {self.service_name} failed: {exc}") from exc

        if response.status_code >= 400:
            raise BackendError(
                f"{method} {path} returned {response.status_code}: {_error_detail(response)}",
                status_code=response.status_code,
            )
        return response

    def _parse(self, response: httpx.Response, model: type[T] | Any) -> T:
        try:
            payload = response.json()
        except ValueError as exc:
            raise ContractError(
                f"{response.request.method} {response.request.url.path} returned non-JSON content."
            ) from exc
        try:
            if isinstance(model, type) and issubclass(model, BaseModel):
                return model.model_validate(payload)  # type: ignore[return-value]
            return TypeAdapter(model).validate_python(payload)
        except ValidationError as exc:
            raise ContractError(
                f"{response.request.method} {response.request.url.path} returned data that "
                f"doesn't match the API contract: {_describe_validation_error(exc)}. "
                "See docs/api-contract.md."
            ) from exc

    def health(self) -> Health:
        return self._parse(self._request("GET", "/health", timeout_s=5.0), Health)


class HttpRagBackend(_HttpBackend):
    """Client for the knowledge assistant API."""

    service_name = "knowledge assistant API"

    def ask(self, request: AskRequest) -> AskResponse:
        response = self._request("POST", "/ask", json=request.model_dump(mode="json"))
        return self._parse(response, AskResponse)

    def reset_session(self, session_id: str) -> None:
        try:
            self._request("DELETE", f"/sessions/{session_id}")
        except BackendError as exc:
            if exc.status_code != 404:  # an unknown session has nothing to clear
                raise

    def filter_options(self) -> FilterOptions:
        return self._parse(self._request("GET", "/filters"), FilterOptions)

    def list_documents(self) -> list[Document]:
        return self._parse(self._request("GET", "/documents"), list[Document])

    def upload_documents(
        self, files: list[FilePayload], *, product: str | None, version: str | None
    ) -> list[Document]:
        multipart = [
            ("files", (f.name, f.data, f.mime_type or "application/octet-stream")) for f in files
        ]
        form = {k: v for k, v in {"product": product, "version": version}.items() if v}
        response = self._request(
            "POST", "/documents", files=multipart, data=form, timeout_s=LONG_TIMEOUT_S
        )
        return self._parse(response, list[Document])

    def delete_document(self, doc_id: str) -> None:
        self._request("DELETE", f"/documents/{doc_id}")

    def reindex(self, *, full: bool = False) -> ReindexResult:
        body = ReindexRequest(full=full).model_dump()
        response = self._request("POST", "/reindex", json=body, timeout_s=LONG_TIMEOUT_S)
        return self._parse(response, ReindexResult)

    def index_stats(self) -> IndexStats:
        return self._parse(self._request("GET", "/index/stats"), IndexStats)

    def run_eval(self, *, k: int = 5) -> RagEvalReport:
        body = RagEvalRequest(k=k).model_dump()
        response = self._request("POST", "/eval", json=body, timeout_s=LONG_TIMEOUT_S)
        return self._parse(response, RagEvalReport)

    def latest_eval(self) -> RagEvalReport | None:
        try:
            return self._parse(self._request("GET", "/eval/latest"), RagEvalReport)
        except BackendError as exc:
            if exc.status_code == 404:
                return None
            raise


class HttpAgentBackend(_HttpBackend):
    """Client for the data agent API."""

    service_name = "data agent API"

    def list_datasets(self) -> list[Dataset]:
        return self._parse(self._request("GET", "/datasets"), list[Dataset])

    def upload_dataset(self, file: FilePayload) -> Dataset:
        multipart = {"file": (file.name, file.data, file.mime_type or "application/octet-stream")}
        response = self._request("POST", "/datasets", files=multipart, timeout_s=LONG_TIMEOUT_S)
        return self._parse(response, Dataset)

    def dataset_schema(self, dataset_id: str) -> DatasetSchema:
        return self._parse(self._request("GET", f"/datasets/{dataset_id}/schema"), DatasetSchema)

    def start_run(self, request: RunRequest) -> RunState:
        response = self._request("POST", "/run", json=request.model_dump(mode="json"))
        return self._parse(response, RunState)

    def get_run(self, run_id: str) -> RunState:
        return self._parse(self._request("GET", f"/runs/{run_id}"), RunState)

    def list_runs(self) -> list[RunSummary]:
        return self._parse(self._request("GET", "/runs"), list[RunSummary])

    def decide_approval(self, run_id: str, decision: ApprovalDecision) -> RunState:
        response = self._request(
            "POST", f"/runs/{run_id}/approval", json=decision.model_dump(mode="json")
        )
        return self._parse(response, RunState)

    def cancel_run(self, run_id: str) -> RunState:
        return self._parse(self._request("POST", f"/runs/{run_id}/cancel"), RunState)

    def run_eval(self) -> AgentEvalReport:
        response = self._request("POST", "/eval", timeout_s=LONG_TIMEOUT_S)
        return self._parse(response, AgentEvalReport)

    def latest_eval(self) -> AgentEvalReport | None:
        try:
            return self._parse(self._request("GET", "/eval/latest"), AgentEvalReport)
        except BackendError as exc:
            if exc.status_code == 404:
                return None
            raise
