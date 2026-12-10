"""Answer quality: run the golden question set and report retrieval and grounding metrics."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from ui import charts
from ui.api.base import BackendError
from ui.api.models import RagEvalCase, RagEvalReport
from ui.components import fmt_datetime, fmt_percent, page_header, show_backend_error
from ui.state import bootstrap, get_rag_backend, get_settings
from ui.text import answer_markdown

CATEGORY_LABELS = {
    "in_corpus": "In corpus",
    "out_of_corpus": "Out of corpus",
    "follow_up": "Follow-up",
}
VIEWS = ["All", "Failed", "Out of corpus", "Follow-ups"]


def report_slot() -> str:
    """Session key for the latest report, kept separately for demo and live backends."""
    return f"kb_eval_{get_settings().mode}"


def run_evaluation(k: int) -> None:
    try:
        with st.spinner("Running the golden set through retrieval and answering…"):
            st.session_state[report_slot()] = get_rag_backend().run_eval(k=k)
    except BackendError as exc:
        show_backend_error(exc, action="run the evaluation")


def outcome(case: RagEvalCase) -> str:
    if case.passed:
        return "Pass"
    if case.category == "out_of_corpus":
        return "Fail: answered instead of declining"
    if case.abstained:
        return "Fail: declined to answer"
    if not case.hit:
        return "Fail: source not retrieved"
    if case.citation_correct is False:
        return "Fail: cited the wrong source"
    return "Fail"


def cases_frame(cases: list[RagEvalCase]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "case_id": c.case_id,
                "outcome": outcome(c),
                "category": CATEGORY_LABELS.get(c.category, c.category),
                "question": c.question,
                "expected": ", ".join(c.expected_doc_ids) or "Should decline",
                "retrieved": ", ".join(c.retrieved_doc_ids[:3]),
                "rank": c.hit_rank,
                "groundedness": None if c.groundedness is None else 100 * c.groundedness,
                "notes": c.notes or "",
            }
            for c in cases
        ]
    )


def metrics(report: RagEvalReport) -> None:
    cols = st.columns(5)
    cols[0].metric(
        f"Hit rate@{report.k}",
        fmt_percent(report.hit_rate_at_k),
        border=True,
        help="Answerable questions where a passage from the expected document was among the "
        f"top {report.k} retrieved.",
    )
    cols[1].metric(
        "MRR",
        f"{report.mrr:.2f}" if report.mrr is not None else "n/a",
        border=True,
        help="Mean reciprocal rank of the first relevant passage (1.0 = always first).",
    )
    cols[2].metric(
        "Groundedness",
        fmt_percent(report.groundedness),
        border=True,
        help="Share of answer sentences supported by the passages they cite.",
    )
    cols[3].metric(
        "Citation accuracy",
        fmt_percent(report.citation_accuracy),
        border=True,
        help="Answerable questions whose answer cites the expected document.",
    )
    cols[4].metric(
        "Abstention accuracy",
        fmt_percent(report.abstention_accuracy),
        border=True,
        help="Questions where the assistant correctly answered or correctly declined.",
    )


def case_detail(case: RagEvalCase) -> None:
    with st.container(border=True):
        st.markdown(f"**{case.case_id}. {case.question}**")
        st.caption(
            f"{CATEGORY_LABELS.get(case.category, case.category)}. {outcome(case)}. "
            + (
                f"Expected: {', '.join(case.expected_doc_ids)}. "
                if case.expected_doc_ids
                else "Expected the assistant to decline. "
            )
            + (
                f"Retrieved, best first: {', '.join(case.retrieved_doc_ids)}."
                if case.retrieved_doc_ids
                else "Nothing retrieved."
            )
        )
        st.markdown(answer_markdown(case.answer) if case.answer else "_No answer recorded._")
        if case.notes:
            st.caption(case.notes)


def main() -> None:
    bootstrap()
    backend = get_rag_backend()
    page_header(
        "Answer quality",
        "Runs the golden questions through retrieval and answering, then checks that the right "
        "source was found, answers stick to their citations, and out-of-scope questions are "
        "declined.",
    )

    slot = report_slot()
    if slot not in st.session_state:
        try:
            st.session_state[slot] = backend.latest_eval()
        except BackendError as exc:
            show_backend_error(exc, action="load the last evaluation")
            st.session_state[slot] = None
    report: RagEvalReport | None = st.session_state[slot]

    controls = st.container(horizontal=True, vertical_alignment="bottom")
    k = controls.segmented_control(
        "Passages retrieved (k)",
        [1, 3, 5, 10],
        default=report.k if report else 5,
        key="kb_eval_k",
        required=True,
    )
    if controls.button("Run evaluation", type="primary", icon=":material/play_arrow:"):
        run_evaluation(int(k or 5))
        report = st.session_state[slot]
    if report:
        controls.caption(
            f"Last run {fmt_datetime(report.created_at)}, {report.cases_total} questions."
        )

    if report is None:
        st.info(
            "No evaluation yet. Run the golden set to measure hit rate@k, groundedness and "
            "abstention.",
            icon=":material/rule:",
        )
        return
    if get_settings().is_demo:
        st.caption(
            ":material/science: Demo results come from the built-in lexical retriever. The "
            "paraphrase questions show where keyword matching falls short."
        )

    metrics(report)
    chart_col, summary_col = st.columns([3, 2], gap="large")
    with chart_col:
        if report.hit_rate_by_k:
            st.altair_chart(charts.hit_rate_by_k(report.hit_rate_by_k, report.k), width="stretch")
    with summary_col:
        failed = [c for c in report.cases if not c.passed]
        by_reason: dict[str, int] = {}
        for case in failed:
            by_reason[outcome(case)] = by_reason.get(outcome(case), 0) + 1
        st.markdown(
            f"**{report.cases_total - len(failed)} of {report.cases_total} questions passed.**"
        )
        if by_reason:
            st.markdown(
                "\n".join(
                    f"- {reason.removeprefix('Fail: ').capitalize()}: {n}"
                    for reason, n in sorted(by_reason.items(), key=lambda x: -x[1])
                )
            )
        counts = pd.Series([c.category for c in report.cases]).value_counts()
        st.caption(
            "Golden set: "
            + ", ".join(f"{n} {CATEGORY_LABELS.get(cat, cat).lower()}" for cat, n in counts.items())
            + "."
        )

    st.subheader("Questions", anchor=False)
    view = st.segmented_control(
        "Show",
        VIEWS,
        default="All",
        key="kb_eval_view",
        label_visibility="collapsed",
        required=True,
    )
    cases = report.cases
    if view == "Failed":
        cases = [c for c in cases if not c.passed]
    elif view == "Out of corpus":
        cases = [c for c in cases if c.category == "out_of_corpus"]
    elif view == "Follow-ups":
        cases = [c for c in cases if c.category == "follow_up"]
    if not cases:
        st.success(
            "Nothing to show: every question in this view passed.", icon=":material/check_circle:"
        )
        return

    frame = cases_frame(cases)
    event = st.dataframe(
        frame,
        key=f"kb_eval_table_{view}",
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
        column_order=[
            "case_id",
            "outcome",
            "category",
            "question",
            "expected",
            "rank",
            "groundedness",
        ],
        column_config={
            "case_id": st.column_config.TextColumn("ID", width=50),
            "outcome": st.column_config.TextColumn("Outcome", width=210),
            "category": st.column_config.TextColumn("Type", width=95),
            "question": st.column_config.TextColumn("Question", width=290),
            "expected": st.column_config.TextColumn("Expected source", width=140),
            "rank": st.column_config.NumberColumn(
                "Rank", width=55, help="Rank of the first relevant document"
            ),
            "groundedness": st.column_config.ProgressColumn(
                "Grounded", min_value=0, max_value=100, format="%.0f%%", width=95
            ),
        },
    )
    rows = event.selection.rows if event else []
    if rows:
        case_detail(cases[rows[0]])
    else:
        st.caption("Select a row to see the answer the assistant gave.")

    downloads = st.container(horizontal=True)
    downloads.download_button(
        "Download results (CSV)",
        cases_frame(report.cases).to_csv(index=False),
        file_name=f"rag-eval-{report.eval_id}.csv",
        mime="text/csv",
        icon=":material/download:",
    )
    downloads.download_button(
        "Download full report (JSON)",
        report.model_dump_json(indent=2),
        file_name=f"rag-eval-{report.eval_id}.json",
        mime="application/json",
        icon=":material/download:",
    )


main()
