"""Mock knowledge-assistant and data-agent APIs, built on the demo backends.

Run both on one port:

    uvicorn mock_api.main:app --port 8000

then point the UI at them:

    UI_BACKEND_MODE=live RAG_API_URL=http://localhost:8000/rag \
    AGENT_API_URL=http://localhost:8000/agent streamlit run streamlit_app.py

Each sub-app follows docs/api-contract.md, so this file is also a compact
reference for the routes, payloads and status codes your real services need.
"""

from __future__ import annotations

from fastapi import FastAPI, File, Form, Request, Response, UploadFile
from fastapi.responses import JSONResponse

from ui.api.base import BackendError, FilePayload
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
from ui.demo.agent_backend import DemoAgentBackend
from ui.demo.rag_backend import DemoRagBackend


async def _backend_error(_: Request, exc: Exception) -> JSONResponse:
    status = exc.status_code if isinstance(exc, BackendError) and exc.status_code else 400
    return JSONResponse(status_code=status, content={"detail": str(exc)})


def create_rag_app(backend: DemoRagBackend | None = None) -> FastAPI:
    rag = backend or DemoRagBackend(latency_s=0.2)
    app = FastAPI(title="Knowledge assistant API (mock)", version="0.1.0")
    app.add_exception_handler(BackendError, _backend_error)

    @app.get("/health")
    def health() -> Health:
        return Health(status="ok", version="mock-0.1.0")

    @app.post("/ask")
    def ask(request: AskRequest) -> AskResponse:
        return rag.ask(request)

    @app.delete("/sessions/{session_id}", status_code=204)
    def reset_session(session_id: str) -> Response:
        rag.reset_session(session_id)
        return Response(status_code=204)

    @app.get("/filters")
    def filters() -> FilterOptions:
        return rag.filter_options()

    @app.get("/documents")
    def documents() -> list[Document]:
        return rag.list_documents()

    @app.post("/documents")
    async def upload(
        files: list[UploadFile] = File(...),
        product: str | None = Form(None),
        version: str | None = Form(None),
    ) -> list[Document]:
        payloads = [
            FilePayload(f.filename or "upload", await f.read(), f.content_type) for f in files
        ]
        return rag.upload_documents(payloads, product=product, version=version)

    @app.delete("/documents/{doc_id}", status_code=204)
    def delete_document(doc_id: str) -> Response:
        rag.delete_document(doc_id)
        return Response(status_code=204)

    @app.post("/reindex")
    def reindex(request: ReindexRequest | None = None) -> ReindexResult:
        return rag.reindex(full=bool(request and request.full))

    @app.get("/index/stats")
    def index_stats() -> IndexStats:
        return rag.index_stats()

    @app.post("/eval")
    def run_eval(request: RagEvalRequest | None = None) -> RagEvalReport:
        return rag.run_eval(k=request.k if request else 5)

    @app.get("/eval/latest")
    def latest_eval() -> RagEvalReport:
        report = rag.latest_eval()
        if report is None:
            raise BackendError("No evaluation has been run yet.", status_code=404)
        return report

    return app


def create_agent_app(backend: DemoAgentBackend | None = None) -> FastAPI:
    agent = backend or DemoAgentBackend(step_delay_s=0.8)
    app = FastAPI(title="Data agent API (mock)", version="0.1.0")
    app.add_exception_handler(BackendError, _backend_error)

    @app.get("/health")
    def health() -> Health:
        return Health(status="ok", version="mock-0.1.0")

    @app.get("/datasets")
    def datasets() -> list[Dataset]:
        return agent.list_datasets()

    @app.post("/datasets")
    async def upload_dataset(file: UploadFile = File(...)) -> Dataset:
        payload = FilePayload(file.filename or "upload", await file.read(), file.content_type)
        return agent.upload_dataset(payload)

    @app.get("/datasets/{dataset_id}/schema")
    def dataset_schema(dataset_id: str) -> DatasetSchema:
        return agent.dataset_schema(dataset_id)

    @app.post("/run")
    def start_run(request: RunRequest) -> RunState:
        return agent.start_run(request)

    @app.get("/runs")
    def runs() -> list[RunSummary]:
        return agent.list_runs()

    @app.get("/runs/{run_id}")
    def get_run(run_id: str) -> RunState:
        return agent.get_run(run_id)

    @app.post("/runs/{run_id}/approval")
    def decide(run_id: str, decision: ApprovalDecision) -> RunState:
        return agent.decide_approval(run_id, decision)

    @app.post("/runs/{run_id}/cancel")
    def cancel(run_id: str) -> RunState:
        return agent.cancel_run(run_id)

    @app.post("/eval")
    def run_eval() -> AgentEvalReport:
        return agent.run_eval()

    @app.get("/eval/latest")
    def latest_eval() -> AgentEvalReport:
        report = agent.latest_eval()
        if report is None:
            raise BackendError("No evaluation has been run yet.", status_code=404)
        return report

    return app


app = FastAPI(title="Capstone mock APIs", version="0.1.0")
app.mount("/rag", create_rag_app())
app.mount("/agent", create_agent_app())


@app.get("/")
def index() -> dict[str, str]:
    return {
        "knowledge_assistant": "/rag (docs at /rag/docs)",
        "data_agent": "/agent (docs at /agent/docs)",
    }
