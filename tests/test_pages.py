"""Every page renders, and the main flows work, using Streamlit's headless AppTest."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from ui.settings import BackendSettings

PAGES = [
    "ui/views/home.py",
    "ui/views/kb_ask.py",
    "ui/views/kb_documents.py",
    "ui/views/kb_evaluation.py",
    "ui/views/agent_run.py",
    "ui/views/agent_history.py",
    "ui/views/agent_evaluation.py",
    "ui/views/settings_page.py",
]


ENTRYPOINT = str(Path(__file__).resolve().parents[1] / "streamlit_app.py")


def app() -> AppTest:
    test = AppTest.from_file(ENTRYPOINT, default_timeout=60)
    test.run()
    return test


def open_page(test: AppTest, page: str) -> AppTest:
    test.switch_page(page)
    test.run()
    return test


@pytest.mark.parametrize("page", PAGES)
def test_page_renders_without_errors(page):
    test = open_page(app(), page)
    assert not test.exception
    assert test.title


def test_ask_flow_shows_citations_follow_ups_and_abstention():
    test = open_page(app(), "ui/views/kb_ask.py")
    test.chat_input[0].set_value("How many days of annual leave do full-time employees get?").run()
    assert not test.exception
    assert any(":yellow-badge[1]" in m.value for m in test.markdown)

    test.chat_input[0].set_value("What about contractors?").run()
    assert any("Searched for" in c.value for c in test.caption)

    test.chat_input[0].set_value("Who won the last cricket world cup?").run()
    assert any("don't have that in the knowledge base" in m.value for m in test.markdown)


def test_agent_run_waits_for_approval_then_saves():
    test = open_page(app(), "ui/views/agent_run.py")
    test.text_area(key="agent_objective").set_value(
        "Which regions grew fastest last quarter and what drove it?"
    ).run()
    next(b for b in test.button if b.label == "Start run").click().run()
    assert not test.exception
    labels = [b.label for b in test.button]
    assert "Approve and write file" in labels

    next(b for b in test.button if b.label == "Approve and write file").click().run()
    assert not test.exception
    assert any("after your approval" in s.value for s in test.success)


def test_live_mode_with_unreachable_api_shows_an_error_not_a_crash():
    test = app()
    test.session_state["backend_settings"] = BackendSettings(
        mode="live", rag_url="http://127.0.0.1:9", agent_url="http://127.0.0.1:9", timeout_s=2
    )
    for page in ("ui/views/kb_documents.py", "ui/views/agent_run.py"):
        open_page(test, page)
        assert not test.exception
        assert any("Couldn't connect" in e.value for e in test.error)
