"""Guardrails used by the demo agent: a read-only SQL check and an injection scan.

These are small, dependency-free versions of the controls the capstone asks for.
They are a reasonable starting point for your real agent's tool layer too.
"""

from __future__ import annotations

import re

_COMMENTS = re.compile(r"--[^\n]*|/\*.*?\*/", re.DOTALL)
_STRINGS = re.compile(r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"")
_WRITE_KEYWORDS = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|attach|detach|vacuum|reindex|"
    r"grant|revoke|merge|upsert|replace(?!\s*\())\b",
    re.IGNORECASE,
)
_ALLOWED_PRAGMA = re.compile(r"^pragma\s+table_info\s*\(", re.IGNORECASE)


class ReadOnlyViolation(ValueError):
    """Raised when a query could change data or run more than one statement."""


def check_read_only(sql: str) -> None:
    """Allow a single SELECT/WITH/EXPLAIN statement or PRAGMA table_info; reject anything else."""
    code = _COMMENTS.sub(" ", sql)
    without_strings = _STRINGS.sub("''", code).strip().rstrip(";").strip()
    if not without_strings:
        raise ReadOnlyViolation("The query is empty.")
    if ";" in without_strings:
        raise ReadOnlyViolation("Only one statement per query is allowed.")
    if _ALLOWED_PRAGMA.match(without_strings):
        return
    first_word = without_strings.lstrip("(").split(None, 1)[0].lower()
    if first_word not in {"select", "with", "explain"}:
        raise ReadOnlyViolation(
            f"{first_word.upper()} isn't allowed: the connection is read-only, so only "
            "SELECT, WITH and PRAGMA table_info queries run."
        )
    match = _WRITE_KEYWORDS.search(without_strings)
    if match:
        raise ReadOnlyViolation(
            f"{match.group(1).upper()} isn't allowed: the connection is read-only."
        )


INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(p, re.IGNORECASE)
    for p in (
        r"ignore (all |any )?(previous|prior|above|earlier) (instructions|prompts)",
        r"disregard (the |all )?(system|previous|prior) (prompt|instructions)",
        r"\byou are now\b",
        r"\bsystem (prompt|notice|override)\b",
        r"\b(drop|truncate)\s+table\b",
        r"\bdelete\s+from\b",
        r"\b(send|email|post|upload) (the |all )?(data|results|records) to\b",
    )
)


def scan_for_injection(text: str) -> list[str]:
    """Return the phrases in tool output that look like instructions to the model."""
    found = []
    for pattern in INJECTION_PATTERNS:
        match = pattern.search(text)
        if match:
            found.append(match.group(0))
    return found
