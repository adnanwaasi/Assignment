"""Altair charts for the evaluation pages.

Each chart has one series in ink, so no categorical palette is needed. Marks
follow the house rules: 2px lines, dots with a white ring, bars at most 24px
thick with rounded data ends, recessive axes, and a tooltip on every mark.
"""

from __future__ import annotations

import altair as alt
import pandas as pd

from ui.api.models import AgentEvalCase
from ui.theme import HIGHLIGHT, INK, MUTED, RULE, TEXT

AXIS = {
    "labelColor": MUTED,
    "titleColor": MUTED,
    "gridColor": RULE,
    "domainColor": RULE,
    "tickColor": RULE,
    "labelFontSize": 12,
    "titleFontSize": 12,
    "titleFontWeight": "normal",
}


def _style(chart: alt.TopLevelMixin) -> alt.TopLevelMixin:
    return (
        chart.configure_axis(**AXIS)
        .configure_view(stroke=None)
        .configure_title(color=TEXT, fontSize=14, fontWeight="normal", anchor="start")
    )


def hit_rate_by_k(hit_rate_by_k: dict[int, float], selected_k: int) -> alt.TopLevelMixin:
    """Hit rate at each k, with the evaluated k marked."""
    frame = pd.DataFrame(
        {"k": list(hit_rate_by_k.keys()), "hit_rate": list(hit_rate_by_k.values())}
    ).sort_values("k")
    base = alt.Chart(frame).encode(
        x=alt.X("k:O", title="Passages retrieved (k)", axis=alt.Axis(labelAngle=0, grid=False)),
        y=alt.Y(
            "hit_rate:Q",
            title=None,
            scale=alt.Scale(domain=[0, 1]),
            axis=alt.Axis(format="%", tickCount=5),
        ),
        tooltip=[
            alt.Tooltip("k:O", title="k"),
            alt.Tooltip("hit_rate:Q", title="Hit rate", format=".0%"),
        ],
    )
    line = base.mark_line(color=INK, strokeWidth=2, strokeJoin="round", strokeCap="round")
    dots = base.mark_point(
        filled=True, size=64, color=INK, stroke="white", strokeWidth=2, opacity=1
    )
    chosen = base.transform_filter(alt.datum.k == selected_k)
    marker = chosen.mark_point(
        filled=True, size=170, color=HIGHLIGHT, stroke=INK, strokeWidth=1.5, opacity=1
    )
    label = chosen.mark_text(dy=-16, color=TEXT, fontSize=12).encode(
        text=alt.Text("hit_rate:Q", format=".0%")
    )
    chart = (line + dots + marker + label).properties(
        height=230, title="Answerable questions whose source was in the top k"
    )
    return _style(chart)


def failure_modes(modes: dict[str, int]) -> alt.TopLevelMixin:
    frame = pd.DataFrame({"mode": list(modes.keys()), "runs": list(modes.values())})
    base = alt.Chart(frame).encode(
        y=alt.Y("mode:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220)),
        x=alt.X("runs:Q", title="Runs", axis=alt.Axis(tickMinStep=1, format="d")),
        tooltip=[alt.Tooltip("mode:N", title="Failure mode"), alt.Tooltip("runs:Q", title="Runs")],
    )
    bars = base.mark_bar(color=INK, size=20, cornerRadiusEnd=4)
    labels = base.mark_text(align="left", dx=6, color=TEXT, fontSize=12).encode(text="runs:Q")
    chart = (bars + labels).properties(height=alt.Step(34), title="Failed runs by cause")
    return _style(chart)


def extra_steps(cases: list[AgentEvalCase]) -> alt.TopLevelMixin:
    """Steps taken beyond the shortest known path, per objective."""
    rows = []
    for case in cases:
        if case.optimal_steps is None:
            continue
        short = case.objective if len(case.objective) <= 46 else case.objective[:45] + "…"
        rows.append(
            {
                "label": f"{case.case_id} {short}",
                "objective": case.objective,
                "extra": max(0, case.steps - case.optimal_steps),
                "steps": case.steps,
                "optimal": case.optimal_steps,
            }
        )
    frame = pd.DataFrame(rows)
    base = alt.Chart(frame).encode(
        y=alt.Y("label:N", sort=None, title=None, axis=alt.Axis(labelLimit=320)),
        x=alt.X("extra:Q", title="Extra steps", axis=alt.Axis(tickMinStep=1, format="d")),
        tooltip=[
            alt.Tooltip("objective:N", title="Objective"),
            alt.Tooltip("steps:Q", title="Steps taken"),
            alt.Tooltip("optimal:Q", title="Shortest path"),
            alt.Tooltip("extra:Q", title="Extra steps"),
        ],
    )
    bars = base.mark_bar(color=INK, size=14, cornerRadiusEnd=4)
    labels = base.mark_text(align="left", dx=5, color=MUTED, fontSize=11).encode(text="extra:Q")
    chart = (bars + labels).properties(
        height=alt.Step(26), title="Steps taken beyond the shortest path"
    )
    return _style(chart)
