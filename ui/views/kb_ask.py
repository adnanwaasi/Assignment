"""Ask: chat with the knowledge base. Answers cite passages; weak matches are refused."""

from __future__ import annotations

import contextlib
import re

import streamlit as st

from ui.api.base import BackendError
from ui.api.models import AskRequest, AskResponse, Citation, FilterOptions, MetadataFilters
from ui.components import page_header, show_backend_error
from ui.examples import KB_SUGGESTIONS
from ui.state import bootstrap, get_rag_backend, reset_conversation
from ui.text import answer_markdown, cited_ids, escape_dollars, highlight_passage, terms_by_citation

FILTER_KEYS = ("kb_filter_types", "kb_filter_products", "kb_filter_versions")


def load_filter_options() -> FilterOptions:
    try:
        return get_rag_backend().filter_options()
    except BackendError:
        return FilterOptions()


def clear_filters() -> None:
    for key in FILTER_KEYS:
        st.session_state[key] = []


def start_new_conversation() -> None:
    # If the backend can't be reached, its copy of the session simply expires on its own.
    with contextlib.suppress(BackendError):
        get_rag_backend().reset_session(st.session_state["kb_session_id"])
    reset_conversation()


def ask_suggestion(question: str) -> None:
    st.session_state["kb_pending_question"] = question


def sidebar() -> tuple[MetadataFilters, int]:
    options = load_filter_options()
    with st.sidebar:
        st.subheader("Search scope", anchor=False)
        doc_types = st.multiselect(
            "Document type",
            options.doc_types,
            key=FILTER_KEYS[0],
            format_func=str.upper,
            placeholder="All types",
        )
        products = st.multiselect(
            "Product", options.products, key=FILTER_KEYS[1], placeholder="All products"
        )
        versions = st.multiselect(
            "Version", options.versions, key=FILTER_KEYS[2], placeholder="All versions"
        )
        top_k = st.slider(
            "Passages to retrieve",
            1,
            10,
            5,
            key="kb_top_k",
            help="Top-k: how many of the best-matching passages the assistant reads before answering.",
        )
        st.subheader("Conversation", anchor=False)
        st.caption(
            "Follow-up questions use earlier turns in this conversation. "
            f"Session `{st.session_state['kb_session_id']}`."
        )
        st.button(
            "New conversation",
            icon=":material/add_comment:",
            on_click=start_new_conversation,
            width="stretch",
        )
    filters = MetadataFilters(doc_types=doc_types, products=products, versions=versions)
    return filters, top_k


def location(citation: Citation) -> str:
    # "2. Entitlement" at the start of a line would render as a numbered list item.
    section = re.sub(r"^(\d+)\.", r"\1\\.", citation.section) if citation.section else None
    parts = [section] if section else []
    if citation.page is not None:
        parts.append(f"page {citation.page}")
    return ", ".join(parts) or "No section information"


def render_note(message_index: int, citation: Citation, terms: set[str]) -> None:
    """One margin note: the source, where in it, and the supporting sentence highlighted."""
    with st.container(key=f"citenote-{message_index}-{citation.id}"):
        st.markdown(f":yellow-badge[{citation.id}] **{escape_dollars(citation.title)}**")
        st.caption(f"{location(citation)}. Match score {citation.score:.2f}.")
        passage, shortened = highlight_passage(citation.snippet, terms)
        st.markdown(passage)
        if shortened:
            with st.expander("Full passage"):
                st.markdown(escape_dollars(citation.snippet))
        st.caption(citation.source)


def answer_meta(response: AskResponse) -> str:
    sentences = []
    if response.standalone_question:
        sentences.append(f"Searched for “{escape_dollars(response.standalone_question)}”.")
    if response.confidence is not None and not response.abstained:
        threshold = (
            f" (threshold {response.threshold:.2f})" if response.threshold is not None else ""
        )
        sentences.append(f"Confidence {response.confidence:.2f}{threshold}.")
    timing = []
    if response.latency_ms is not None:
        timing.append(f"{response.latency_ms:,} ms")
    if response.usage:
        timing.append(f"{response.usage.total_tokens:,} tokens")
    if timing:
        sentences.append(", ".join(timing) + ".")
    return " ".join(sentences)


def render_response(message_index: int, response: AskResponse) -> None:
    if response.abstained:
        with st.container(key=f"abstain-{message_index}"):
            st.markdown(f"**{escape_dollars(response.answer)}**")
            if response.confidence is not None and response.threshold is not None:
                st.caption(
                    f"The best passage scored {response.confidence:.2f}, below the "
                    f"{response.threshold:.2f} needed to answer. Try different words, or clear "
                    "the search scope filters if any are set."
                )
            else:
                st.caption("No passage was relevant enough to answer from.")
        if response.citations:
            with st.expander(f"Closest passages ({len(response.citations)}), not used"):
                for citation in response.citations[:3]:
                    st.markdown(
                        f"**{escape_dollars(citation.title)}**, {location(citation)}: "
                        f"score {citation.score:.2f}"
                    )
        meta = answer_meta(response)
        if meta:
            st.caption(meta)
        return

    order = cited_ids(response.answer)
    by_id = {c.id: c for c in response.citations}
    cited = [by_id[i] for i in order if i in by_id]
    others = [c for c in response.citations if c.id not in order]
    terms = terms_by_citation(response.answer)

    answer_col, notes_col = st.columns([3, 2], gap="large")
    with answer_col:
        st.markdown(answer_markdown(response.answer))
        meta = answer_meta(response)
        if meta:
            st.caption(meta)
    with notes_col:
        for citation in cited:
            render_note(message_index, citation, terms.get(citation.id, set()))
        if others:
            with st.expander(f"{len(others)} more retrieved, not cited"):
                for citation in others:
                    st.markdown(
                        f"**{escape_dollars(citation.title)}**  \n{location(citation)}, "
                        f"score {citation.score:.2f}"
                    )


def render_message(index: int, message: dict) -> None:
    if message["role"] == "user":
        with st.chat_message("user", avatar=":material/person:"):
            st.markdown(escape_dollars(message["content"]))
        return
    with st.chat_message("assistant", avatar=":material/menu_book:"):
        if "error" in message:
            st.error(message["error"], icon=":material/error:")
        else:
            render_response(index, message["response"])


def empty_state() -> None:
    st.markdown(
        "Ask about company policies, product documentation or support FAQs. Try one of these:"
    )
    row = st.container(horizontal=True, gap="small")
    for question in KB_SUGGESTIONS:
        row.button(question, on_click=ask_suggestion, args=(question,), key=f"suggest-{question}")
    st.caption(
        "The last example isn't covered by the documents, to show how the assistant declines."
    )


def main() -> None:
    bootstrap()
    filters, top_k = sidebar()
    page_header(
        "Ask the knowledge base",
        "Answers come only from indexed documents. Every statement links to the passage it "
        "came from, and the assistant says so when the documents don't cover a question.",
    )

    if not filters.is_empty():
        scope = ", ".join(
            [*(t.upper() for t in filters.doc_types), *filters.products, *filters.versions]
        )
        left, right = st.columns([5, 1], vertical_alignment="center")
        left.caption(f":material/filter_alt: Searching only: {scope}")
        right.button("Clear filters", on_click=clear_filters, width="stretch")

    messages: list[dict] = st.session_state["kb_messages"]
    if not messages:
        empty_state()
    for index, message in enumerate(messages):
        render_message(index, message)

    question = st.chat_input("Ask about policies, product docs or FAQs")
    question = question or st.session_state.pop("kb_pending_question", None)
    if not question:
        return

    messages.append({"role": "user", "content": question})
    render_message(len(messages) - 1, messages[-1])
    request = AskRequest(
        question=question,
        session_id=st.session_state["kb_session_id"],
        top_k=top_k,
        filters=filters,
    )
    with st.chat_message("assistant", avatar=":material/menu_book:"):
        try:
            with st.spinner("Searching the knowledge base…"):
                response = get_rag_backend().ask(request)
        except BackendError as exc:
            show_backend_error(exc, action="get an answer")
            messages.append({"role": "assistant", "error": str(exc)})
            return
        messages.append({"role": "assistant", "response": response})
        render_response(len(messages) - 1, response)


main()
