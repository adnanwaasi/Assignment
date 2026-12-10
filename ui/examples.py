"""Example questions and objectives offered as one-click starters.

They match the demo corpus and datasets. Edit them to match yours once your
backends are connected.
"""

from __future__ import annotations

KB_SUGGESTIONS: tuple[str, ...] = (
    "How many days of annual leave do full-time employees get?",
    "What is the rate limit for the v3 API?",
    "How do I verify webhook signatures?",
    "What's the weather in Paris today?",
)
"""Shown on the empty Ask page. The last one is outside the demo corpus, to show abstention."""

AGENT_EXAMPLES: dict[str, list[str]] = {
    "retail-sales-2025": [
        "Which regions grew fastest last quarter and what drove it?",
        "Show the monthly revenue trend by channel and which channel has the best margin.",
        "Profile this dataset.",
    ],
    "support-tickets-2025": [
        "Which ticket categories take longest to resolve, and is CSAT lower for them?",
        "Profile this dataset.",
    ],
}
AGENT_DEFAULT_EXAMPLES: list[str] = ["Profile this dataset."]
