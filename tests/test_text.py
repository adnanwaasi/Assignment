from ui.text import (
    answer_markdown,
    cited_ids,
    escape_dollars,
    highlight_passage,
    terms_by_citation,
)


def test_citation_markers_become_highlighted_tabs():
    md = answer_markdown("Leave is 24 days [1]. Carry over 5 days [1, 2].")
    assert ":yellow-badge[1]" in md
    assert ":yellow-badge[1] :yellow-badge[2]" in md
    assert "days [1]" not in md


def test_markers_inside_code_are_left_alone():
    md = answer_markdown("Use `items[0]` and see [1].")
    assert "`items[0]`" in md
    assert ":yellow-badge[1]" in md


def test_cited_ids_keep_first_appearance_order():
    assert cited_ids("b [2] a [1] again [2, 3]") == [2, 1, 3]
    assert cited_ids("no citations here") == []


def test_dollars_are_escaped_outside_code_only():
    text = "Revenue was $49,131 vs $30,341.\n\n```sql\nSELECT '$' AS c;\n```"
    escaped = escape_dollars(text)
    assert r"\$49,131" in escaped
    assert "SELECT '$' AS c;" in escaped


def test_terms_attach_to_the_following_marker():
    terms = terms_by_citation("Employees accrue annual leave. [1] Contractors are excluded. [2]")
    assert "annual" in terms[1]
    assert "contractor" in terms[2]
    assert "contractor" not in terms[1]


def test_highlight_marks_the_supporting_sentence():
    passage = (
        "Full-time employees accrue 24 days of paid annual leave per year. "
        "Part-time employees accrue leave pro rata. "
        "Contractors are not eligible."
    )
    terms = terms_by_citation("Full-time employees accrue 24 days of paid annual leave. [1]")[1]
    md, shortened = highlight_passage(passage, terms)
    assert md.startswith(":yellow-background[Full-time employees accrue 24 days")
    assert "Contractors are not eligible." in md and not shortened


def test_highlight_shortens_long_passages_around_the_match():
    filler = " ".join(
        f"Sentence number {i} talks about something else entirely." for i in range(20)
    )
    passage = filler + " The webhook signature uses HMAC-SHA256. " + filler
    terms = {"webhook", "signature", "hmac-sha256"}
    md, shortened = highlight_passage(passage, terms, max_chars=300)
    assert shortened
    assert ":yellow-background[The webhook signature uses HMAC-SHA256.]" in md
    assert md.startswith("…") and md.endswith("…")
