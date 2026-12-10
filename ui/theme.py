"""Design tokens and the small amount of CSS that Streamlit's theme can't express.

Colours, fonts and radii live in .streamlit/config.toml. The one rule of the
palette: highlighter yellow marks what a person should check (citations, cited
passages, pending approvals) and nothing else.
"""

from __future__ import annotations

import streamlit as st

INK = "#1D2A44"  # primary actions, headings, chart marks
TEXT = "#252B36"
MUTED = "#5D6573"
PAPER = "#FFFFFF"
BOARD = "#EEF1F0"  # sidebar
RULE = "#D5DBE0"
RULE_STRONG = "#AEB8C6"
HIGHLIGHT = "#FFE45C"  # evidence and approvals
HIGHLIGHT_WASH = "#FFFBE6"
OK = "#18794E"
STOP = "#B42318"
GUARD = "#B54708"

CSS = f"""
<style>
/* Lede under page titles: a readable measure, quieter than body text. */
.lede {{
  color: {MUTED};
  font-size: 1.05rem;
  line-height: 1.5;
  max-width: 68ch;
  margin: -0.4rem 0 0.75rem;
}}

/* Margin notes beside an answer. The yellow rule marks evidence to check. */
div[class*="st-key-citenote-"] {{
  border-left: 3px solid {HIGHLIGHT};
  padding-left: 0.85rem;
}}
div[class*="st-key-citenote-"] [data-testid="stMarkdownContainer"] p {{
  font-size: 0.92rem;
  line-height: 1.5;
}}

/* Abstention reads as a deliberate answer, not an error. */
div[class*="st-key-abstain-"] {{
  border: 1px dashed {RULE_STRONG};
  border-radius: 6px;
  padding: 0.8rem 1rem;
  background: #F7F8F8;
}}

/* Reports: keep their headings below the page title in the hierarchy. */
div[class*="st-key-report-"] h1 {{ font-size: 1.5rem !important; }}
div[class*="st-key-report-"] h2 {{ font-size: 1.2rem !important; padding-top: 0.9rem !important; }}
div[class*="st-key-report-"] h3 {{ font-size: 1.05rem !important; }}

/* A file write waiting for a person's decision. */
div.st-key-approval-card {{
  border-left: 6px solid {HIGHLIGHT};
  background: {HIGHLIGHT_WASH};
  border-radius: 6px;
  padding: 1rem 1.25rem 1.1rem;
}}

/* Index changes not yet applied. */
div.st-key-pending-callout {{
  border-left: 4px solid {RULE_STRONG};
  background: #F6F7F8;
  border-radius: 6px;
  padding: 0.75rem 1rem;
}}

/* Plan, then the act/observe/verify loop, then finalize. */
.phase-loop {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.9rem;
  color: {MUTED};
  margin: 0.15rem 0 0.35rem;
}}
.phase-loop .phase {{
  padding: 0.12rem 0.55rem;
  border: 1px solid {RULE};
  border-radius: 4px;
  background: {PAPER};
}}
.phase-loop .phase.seen {{ color: {INK}; border-color: {RULE_STRONG}; }}
.phase-loop .phase.current {{
  color: {PAPER};
  background: {INK};
  border-color: {INK};
  font-weight: 600;
}}
.phase-loop .loop {{
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.2rem 0.45rem;
  border: 1px dashed {RULE_STRONG};
  border-radius: 6px;
}}
.phase-loop .count {{ font-size: 0.8rem; }}
.phase-loop .sep {{ color: {RULE_STRONG}; }}

@media (prefers-reduced-motion: reduce) {{
  * {{ animation: none !important; transition: none !important; }}
}}
</style>
"""


def inject() -> None:
    """Add the app's CSS. Call on every script run, before any page content."""
    st.html(CSS)
