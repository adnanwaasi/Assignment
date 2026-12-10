"""Knowledge base: add, update and remove documents, then refresh the index."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from ui.api.base import BackendError, FilePayload, RagBackend
from ui.api.models import Document
from ui.components import fmt_datetime, fmt_relative, page_header, show_backend_error
from ui.state import bootstrap, get_rag_backend

STATUS_LABELS = {
    "indexed": "Indexed",
    "pending": "New, not indexed yet",
    "stale": "Changed, re-index needed",
    "deleted": "Removed, still in index",
    "failed": "Indexing failed",
}
UPLOAD_TYPES = ["pdf", "md", "markdown", "html", "htm", "txt"]


def flash(message: str, icon: str = ":material/check_circle:") -> None:
    st.session_state["kb_flash"] = (message, icon)


def refresh_index(backend: RagBackend, *, full: bool) -> None:
    label = "Rebuilding the whole index…" if full else "Refreshing changed documents…"
    try:
        with st.spinner(label):
            result = backend.reindex(full=full)
    except BackendError as exc:
        show_backend_error(exc, action="refresh the index")
        return
    changes = []
    if result.added:
        changes.append(f"{result.added} added")
    if result.updated:
        changes.append(f"{result.updated} updated")
    if result.removed:
        changes.append(f"{result.removed} removed")
    summary = ", ".join(changes) if changes else "no changes"
    seconds = f" in {result.duration_ms / 1000:.1f} s" if result.duration_ms else ""
    flash(f"Index refreshed{seconds}: {summary}. {result.chunks_total:,} chunks are searchable.")
    st.rerun()


@st.dialog("Upload documents")
def upload_dialog(backend: RagBackend, products: list[str]) -> None:
    st.markdown(
        "Add PDF, Markdown, HTML or text files. A file with the same name as an existing "
        "document replaces it."
    )
    files = st.file_uploader(
        "Files", type=UPLOAD_TYPES, accept_multiple_files=True, label_visibility="collapsed"
    )
    product = st.selectbox(
        "Product",
        products,
        index=None,
        accept_new_options=True,
        placeholder="Choose or type a product",
        help="Stored as metadata, so people can filter answers by product.",
    )
    version = st.text_input("Version", placeholder="For example v3 or 2026")
    if st.button("Upload", type="primary", icon=":material/upload:", disabled=not files):
        payloads = [FilePayload(f.name, f.getvalue(), f.type) for f in files or []]
        try:
            with st.spinner("Uploading…"):
                created = backend.upload_documents(
                    payloads, product=product or None, version=version.strip() or None
                )
        except BackendError as exc:
            st.error(str(exc), icon=":material/error:")
            return
        noun = "document" if len(created) == 1 else "documents"
        flash(
            f"Uploaded {len(created)} {noun}. Refresh the index to make "
            f"{'it' if len(created) == 1 else 'them'} searchable.",
            ":material/upload_file:",
        )
        st.rerun()


@st.dialog("Remove documents")
def remove_dialog(backend: RagBackend, docs: list[Document]) -> None:
    st.markdown("These documents will be removed from the corpus:")
    st.markdown("\n".join(f"- {d.title} ({d.source})" for d in docs))
    st.caption("They stay searchable until you refresh the index.")
    noun = "document" if len(docs) == 1 else "documents"
    if st.button(f"Remove {len(docs)} {noun}", type="primary", icon=":material/delete:"):
        try:
            for doc in docs:
                backend.delete_document(doc.doc_id)
        except BackendError as exc:
            st.error(str(exc), icon=":material/error:")
            return
        flash(
            f"Removed {len(docs)} {noun}. Refresh the index to drop them from answers.",
            ":material/delete:",
        )
        st.rerun()


def documents_frame(docs: list[Document]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "doc_id": d.doc_id,
                "title": d.title,
                "type": d.doc_type.upper(),
                "product": d.product or "",
                "version": d.version or "",
                "status": STATUS_LABELS.get(d.status, d.status),
                "chunks": d.chunks,
                "pages": str(d.pages) if d.pages is not None else "",
                "indexed_at": d.indexed_at.astimezone() if d.indexed_at else None,
                "source": d.source,
            }
            for d in docs
        ],
        columns=[
            "doc_id",
            "title",
            "type",
            "product",
            "version",
            "status",
            "chunks",
            "pages",
            "indexed_at",
            "source",
        ],
    )


def main() -> None:
    bootstrap()
    backend = get_rag_backend()
    page_header(
        "Knowledge base",
        "Add, update or remove documents, then refresh the index so answers use the latest "
        "versions.",
    )
    message = st.session_state.pop("kb_flash", None)
    if message:
        st.success(message[0], icon=message[1])

    try:
        stats = backend.index_stats()
        docs = backend.list_documents()
        options = backend.filter_options()
    except BackendError as exc:
        show_backend_error(exc, action="load the knowledge base")
        return

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Documents in the index", f"{stats.documents:,}")
    m2.metric("Searchable chunks", f"{stats.chunks:,}")
    m3.metric(
        "Changes waiting",
        f"{stats.pending_changes:,}",
        help="Added, changed or removed documents that the index doesn't reflect yet.",
    )
    m4.metric(
        "Last refreshed",
        fmt_relative(stats.last_indexed_at),
        help=fmt_datetime(stats.last_indexed_at),
    )

    if stats.pending_changes:
        with st.container(key="pending-callout"):
            text, action = st.columns([4, 1], vertical_alignment="center")
            pending = [d for d in docs if d.status in {"pending", "stale", "deleted"}]
            counts = {
                s: sum(1 for d in pending if d.status == s) for s in ("pending", "stale", "deleted")
            }
            parts = [f"{counts['pending']} new"] if counts["pending"] else []
            parts += [f"{counts['stale']} changed"] if counts["stale"] else []
            parts += [f"{counts['deleted']} removed"] if counts["deleted"] else []
            text.markdown(
                f"**{stats.pending_changes} change{'s' if stats.pending_changes != 1 else ''} "
                f"not in the index yet** ({', '.join(parts)}). Answers still use the previous "
                "versions until you refresh."
            )
            if action.button(
                "Refresh index",
                type="primary",
                icon=":material/sync:",
                width="stretch",
                key="refresh-pending",
            ):
                refresh_index(backend, full=False)

    toolbar = st.container(horizontal=True, vertical_alignment="bottom", gap="small")
    query = toolbar.text_input(
        "Find a document", placeholder="Search titles and file names", key="docs_search", width=320
    )
    type_filter = toolbar.pills(
        "Type", [t.upper() for t in options.doc_types], selection_mode="multi", key="docs_types"
    )
    toolbar.space("stretch")
    if toolbar.button("Upload documents", icon=":material/upload:"):
        upload_dialog(backend, options.products)
    with toolbar.popover("Refresh index", icon=":material/sync:"):
        st.markdown("Re-embed documents that were added or changed, and drop removed ones.")
        if st.button("Refresh changed documents", type="primary", width="stretch"):
            refresh_index(backend, full=False)
        st.markdown("Or rebuild every chunk, for example after changing the chunk size.")
        if st.button("Rebuild the whole index", width="stretch"):
            refresh_index(backend, full=True)

    frame = documents_frame(docs)
    if query:
        needle = query.lower()
        frame = frame[
            frame["title"].str.lower().str.contains(needle, regex=False)
            | frame["source"].str.lower().str.contains(needle, regex=False)
        ]
    if type_filter:
        frame = frame[frame["type"].isin(type_filter)]
    frame = frame.reset_index(drop=True)

    if frame.empty:
        st.info(
            "No documents match. Clear the search, or upload PDF, Markdown, HTML or text files "
            "to build the knowledge base.",
            icon=":material/search_off:",
        )
        return

    event = st.dataframe(
        frame,
        key="docs_table",
        hide_index=True,
        on_select="rerun",
        selection_mode="multi-row",
        column_order=[
            "title",
            "type",
            "product",
            "version",
            "status",
            "chunks",
            "pages",
            "indexed_at",
            "source",
        ],
        column_config={
            "title": st.column_config.TextColumn("Title", width=230),
            "type": st.column_config.TextColumn("Type", width=55),
            "product": st.column_config.TextColumn("Product", width=115),
            "version": st.column_config.TextColumn("Version", width=65),
            "status": st.column_config.TextColumn("Status", width=165),
            "chunks": st.column_config.NumberColumn("Chunks", width=60),
            "pages": st.column_config.TextColumn("Pages", width=55),
            "indexed_at": st.column_config.DatetimeColumn(
                "Indexed", format="D MMM, HH:mm", width=100
            ),
            "source": st.column_config.TextColumn("Source", width=220),
        },
    )
    selected_rows = event.selection.rows if event else []
    by_id = {d.doc_id: d for d in docs}
    selected = [by_id[frame.iloc[i]["doc_id"]] for i in selected_rows if i < len(frame)]
    removable = [d for d in selected if d.status != "deleted"]

    footer = st.container(horizontal=True, vertical_alignment="center")
    footer.caption(
        f"Showing {len(frame)} of {len(docs)} documents. Select rows to remove them. "
        f"Index: {stats.vector_store or 'unknown store'}; embeddings: "
        f"{stats.embedding_model or 'unknown'}; chunks of {stats.chunk_size or '?'} characters "
        f"with {stats.chunk_overlap or 0} overlap."
    )
    if removable:
        noun = "document" if len(removable) == 1 else "documents"
        if footer.button(f"Remove {len(removable)} {noun}", icon=":material/delete:"):
            remove_dialog(backend, removable)


main()
