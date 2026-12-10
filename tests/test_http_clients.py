"""The HTTP clients against the mock API: contract round trips and error handling."""

import httpx
import pytest

from ui.api.base import BackendError, BackendUnavailable, ContractError, FilePayload
from ui.api.http_client import HttpAgentBackend, HttpRagBackend
from ui.api.models import ApprovalDecision, AskRequest, RunRequest


def test_ask_round_trip(rag_http):
    response = rag_http.ask(
        AskRequest(question="How do I verify webhook signatures?", session_id="h1")
    )
    assert response.citations[0].doc_id == "api-v3-webhooks"
    assert rag_http.health().status == "ok"


def test_upload_reindex_and_delete_over_http(rag_http):
    files = [
        FilePayload(
            "travel-faq.txt", b"Taxis to the airport are reimbursed up to 50 USD.", "text/plain"
        )
    ]
    [doc] = rag_http.upload_documents(files, product="Company-wide", version="2026")
    assert doc.status == "pending"
    assert rag_http.reindex().added == 1
    assert rag_http.index_stats().pending_changes == 0
    rag_http.delete_document(doc.doc_id)
    assert rag_http.reindex(full=True).removed == 1


def test_latest_eval_is_none_until_run(rag_http):
    assert rag_http.latest_eval() is None
    report = rag_http.run_eval(k=3)
    assert report.k == 3
    assert rag_http.latest_eval().eval_id == report.eval_id


def test_agent_run_with_approval_over_http(agent_http):
    datasets = agent_http.list_datasets()
    assert {d.dataset_id for d in datasets} >= {"retail-sales-2025", "support-tickets-2025"}
    state = agent_http.start_run(
        RunRequest(
            dataset_id="retail-sales-2025", objective="Which regions grew fastest last quarter?"
        )
    )
    state = agent_http.get_run(state.run_id)
    assert state.status == "awaiting_approval"
    state = agent_http.decide_approval(
        state.run_id,
        ApprovalDecision(
            approval_id=state.pending_approval.approval_id, approved=True, note="Looks right"
        ),
    )
    state = agent_http.get_run(state.run_id)
    assert state.status == "completed" and state.report_path
    assert agent_http.list_runs()[0].run_id == state.run_id


def test_dataset_upload_over_http(agent_http):
    dataset = agent_http.upload_dataset(FilePayload("tiny.csv", b"a,b\n1,x\n2,y\n", "text/csv"))
    schema = agent_http.dataset_schema(dataset.dataset_id)
    assert [c.name for c in schema.tables[0].columns] == ["a", "b"]


def test_not_found_maps_to_backend_error(agent_http):
    with pytest.raises(BackendError) as excinfo:
        agent_http.get_run("does-not-exist")
    assert excinfo.value.status_code == 404
    assert "doesn't exist" in str(excinfo.value)


def test_unreachable_backend_raises_unavailable():
    backend = HttpRagBackend("http://127.0.0.1:9", timeout_s=2)
    with pytest.raises(BackendUnavailable, match="Couldn't connect"):
        backend.index_stats()


def test_contract_mismatch_raises_contract_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"documents": "many"})

    client = httpx.Client(base_url="http://fake", transport=httpx.MockTransport(handler))
    backend = HttpRagBackend("http://fake", client=client)
    with pytest.raises(ContractError, match="doesn't match the API contract"):
        backend.index_stats()


def test_bearer_token_is_sent():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["auth"] = request.headers.get("authorization")
        return httpx.Response(200, json={"status": "ok"})

    client = httpx.Client(base_url="http://fake", transport=httpx.MockTransport(handler))
    HttpAgentBackend("http://fake", api_token="secret-token", client=client).health()
    assert seen["auth"] == "Bearer secret-token"
