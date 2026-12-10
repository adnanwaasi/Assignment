"""The demo knowledge assistant behaves like the contract describes."""

from ui.api.base import FilePayload
from ui.api.models import AskRequest, MetadataFilters
from ui.demo.corpus import GOLDEN_SET
from ui.demo.rag_backend import ABSTAIN_MESSAGE, rewrite_follow_up


def ask(rag, question, session="s1", **kwargs):
    return rag.ask(AskRequest(question=question, session_id=session, **kwargs))


def test_answer_cites_the_right_document_with_section_and_page(rag):
    response = ask(rag, "How many days of annual leave do full-time employees get?")
    assert not response.abstained
    assert "[1]" in response.answer
    first = response.citations[0]
    assert first.doc_id == "pol-annual-leave"
    assert first.section and first.page is not None
    assert "24 days" in response.answer


def test_follow_up_uses_the_previous_question(rag):
    ask(rag, "What is the rate limit for the v3 API?")
    response = ask(rag, "And for v2?")
    assert response.standalone_question == "What is the rate limit for the v2 API?"
    assert response.citations[0].doc_id == "api-v2-rate-limits"
    assert "300 requests per minute" in response.answer


def test_follow_up_rewrite_appends_new_subject():
    rewritten = rewrite_follow_up("What about contractors?", "How many days of annual leave?")
    assert rewritten == "How many days of annual leave, for contractors?"
    assert rewrite_follow_up("How do I export data?", "Anything") == "How do I export data?"


def test_out_of_corpus_question_abstains(rag):
    response = ask(rag, "What's the weather in Paris today?")
    assert response.abstained
    assert response.answer == ABSTAIN_MESSAGE
    assert "[1]" not in response.answer


def test_filters_restrict_retrieval(rag):
    response = ask(
        rag,
        "How many days of annual leave do full-time employees get?",
        filters=MetadataFilters(products=["Mobile App"]),
    )
    assert all(c.doc_id.startswith("mobile") for c in response.citations)


def test_new_documents_are_searchable_only_after_reindex(rag):
    note = b"# Parking\n\nStaff parking permits cost 40 USD per month and renew every January."
    [doc] = rag.upload_documents(
        [FilePayload("parking-policy.md", note)], product="Company-wide", version="2026"
    )
    assert doc.status == "pending"
    assert rag.index_stats().pending_changes == 1
    assert ask(rag, "How much do parking permits cost?", session="a").abstained

    result = rag.reindex()
    assert result.added == 1
    response = ask(rag, "How much do parking permits cost?", session="b")
    assert not response.abstained
    assert response.citations[0].doc_id == doc.doc_id


def test_removed_documents_leave_the_index_on_refresh(rag):
    rag.delete_document("faq-login")
    assert any(d.status == "deleted" for d in rag.list_documents())
    assert not ask(rag, "How long is a password reset link valid?", session="a").abstained
    assert rag.reindex().removed == 1
    response = ask(rag, "How long is a password reset link valid?", session="b")
    assert all(c.doc_id != "faq-login" for c in response.citations)


def test_unsupported_upload_is_rejected(rag):
    import pytest

    from ui.api.base import BackendError

    with pytest.raises(BackendError, match="only PDF, Markdown, HTML and TXT"):
        rag.upload_documents([FilePayload("slides.pptx", b"x")], product=None, version=None)


def test_evaluation_covers_the_golden_set(rag):
    report = rag.run_eval(k=5)
    assert report.cases_total == len(GOLDEN_SET) >= 20
    assert 0.0 <= report.hit_rate_at_k <= 1.0
    assert report.groundedness is not None and report.groundedness > 0.9
    assert sorted(report.hit_rate_by_k) == list(range(1, 11))
    out_of_corpus = [c for c in report.cases if c.category == "out_of_corpus"]
    assert out_of_corpus and all(c.passed for c in out_of_corpus)
    assert rag.latest_eval() is report
