"""Text helpers shared by the pages: tokenising, citation markers and safe Markdown."""

from __future__ import annotations

import re

_TOKEN = re.compile(r"[a-z0-9]+(?:[.\-][a-z0-9]+)*")
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"“(])")
_CODE = re.compile(r"(```.*?```|`[^`\n]*`)", re.DOTALL)
_MARKER = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")

STOPWORDS = frozenset(
    [
        "a",
        "about",
        "above",
        "after",
        "again",
        "all",
        "also",
        "am",
        "an",
        "and",
        "any",
        "are",
        "as",
        "at",
        "be",
        "because",
        "been",
        "before",
        "being",
        "below",
        "between",
        "both",
        "but",
        "by",
        "can",
        "could",
        "did",
        "do",
        "does",
        "doing",
        "down",
        "during",
        "each",
        "few",
        "for",
        "from",
        "further",
        "get",
        "gets",
        "got",
        "had",
        "has",
        "have",
        "having",
        "he",
        "her",
        "here",
        "hers",
        "herself",
        "him",
        "himself",
        "his",
        "how",
        "i",
        "if",
        "in",
        "into",
        "is",
        "it",
        "its",
        "itself",
        "just",
        "me",
        "more",
        "most",
        "my",
        "myself",
        "no",
        "nor",
        "not",
        "now",
        "of",
        "off",
        "on",
        "once",
        "only",
        "or",
        "other",
        "our",
        "ours",
        "ourselves",
        "out",
        "over",
        "own",
        "same",
        "she",
        "should",
        "so",
        "some",
        "such",
        "than",
        "that",
        "the",
        "their",
        "theirs",
        "them",
        "themselves",
        "then",
        "there",
        "these",
        "they",
        "this",
        "those",
        "through",
        "to",
        "too",
        "under",
        "until",
        "up",
        "very",
        "was",
        "we",
        "were",
        "what",
        "when",
        "where",
        "which",
        "while",
        "who",
        "whom",
        "why",
        "will",
        "with",
        "would",
        "you",
        "your",
        "yours",
        "yourself",
        "yourselves",
        "many",
        "much",
        "long",
        "quickly",
        "whats",
        "there's",
        "what's",
        "i'm",
        "let",
        "us",
        "tell",
        "know",
        "please",
    ]
)


def stem(word: str) -> str:
    """Very light suffix stripping, enough to match plurals and simple verb forms.

    "require", "requires" and "required" all become "requir".
    """
    if len(word) <= 3 or word[0].isdigit():
        return word
    for suffix, replacement in (("ies", "y"), ("sses", "ss"), ("ing", ""), ("ed", "")):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)] + replacement
            break
    else:
        if word.endswith("es") and word[-3] in "sxz":
            word = word[:-2]
        elif word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
    if word.endswith("e") and len(word) > 4:
        word = word[:-1]
    return word


def tokenize(text: str) -> list[str]:
    """Lowercase, split into word tokens, drop stopwords and stem."""
    words = _TOKEN.findall(text.lower().replace("’", "'"))
    return [stem(w) for w in words if w not in STOPWORDS and len(w) > 1]


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENTENCE_SPLIT.split(text) if s.strip()]


def _outside_code(markdown: str, transform: callable) -> str:  # type: ignore[valid-type]
    parts = _CODE.split(markdown)
    return "".join(p if p.startswith("`") else transform(p) for p in parts)


def escape_dollars(markdown: str) -> str:
    """Escape $ outside code so Streamlit shows amounts instead of rendering LaTeX."""
    return _outside_code(markdown, lambda s: s.replace("$", r"\$"))


def escape_directive(text: str) -> str:
    """Escape characters that would end a Streamlit `:color[...]` directive early."""
    return text.replace("\\", "\\\\").replace("[", r"\[").replace("]", r"\]").replace("$", r"\$")


def cited_ids(answer: str) -> list[int]:
    """Citation numbers in the order they first appear, e.g. "... [2] ... [1, 2]" -> [2, 1]."""
    seen: list[int] = []
    for match in _MARKER.finditer(answer):
        for number in match.group(1).split(","):
            value = int(number)
            if value not in seen:
                seen.append(value)
    return seen


def answer_markdown(answer: str) -> str:
    """Answer text ready for st.markdown: citation markers become highlighted tabs."""

    def transform(segment: str) -> str:
        segment = segment.replace("$", r"\$")
        return _MARKER.sub(
            lambda m: " ".join(f":yellow-badge[{n.strip()}]" for n in m.group(1).split(",")),
            segment,
        )

    return _outside_code(answer, transform)


def strip_markers(text: str) -> str:
    return re.sub(r"\s*" + _MARKER.pattern, "", text).strip()


def terms_by_citation(answer: str) -> dict[int, set[str]]:
    """Map each citation number to the words of the answer text it supports.

    Text between one marker and the next is attributed to the later marker, which
    works whether answers cite after each sentence or after a group of sentences.
    """
    terms: dict[int, set[str]] = {}
    last_end = 0
    for match in _MARKER.finditer(answer):
        segment_terms = set(tokenize(answer[last_end : match.start()]))
        for number in match.group(1).split(","):
            terms.setdefault(int(number), set()).update(segment_terms)
        last_end = match.end()
    return terms


def highlight_passage(passage: str, terms: set[str], max_chars: int = 480) -> tuple[str, bool]:
    """Highlight the passage sentences that support the answer.

    Returns Markdown and whether the passage was shortened to fit `max_chars`.
    """
    sentences = split_sentences(passage) or [passage]
    scores = []
    for sentence in sentences:
        words = set(tokenize(sentence))
        scores.append(len(words & terms) / len(words) if words else 0.0)
    best = max(scores) if scores else 0.0
    marked = {i for i, s in enumerate(scores) if terms and s >= 0.5 and s >= 0.6 * best}

    keep = list(range(len(sentences)))
    if len(passage) > max_chars and marked:
        first, last = min(marked), max(marked)
        keep = list(range(max(0, first - 1), min(len(sentences), last + 2)))
    elif len(passage) > max_chars:
        keep = list(range(min(2, len(sentences))))
    shortened = len(keep) < len(sentences)

    pieces = []
    for i in keep:
        sentence = sentences[i]
        if i in marked:
            pieces.append(f":yellow-background[{escape_directive(sentence)}]")
        else:
            pieces.append(sentence.replace("$", r"\$"))
    text = " ".join(pieces)
    if shortened and keep[0] > 0:
        text = "… " + text
    if shortened and keep[-1] < len(sentences) - 1:
        text += " …"
    return text, shortened
