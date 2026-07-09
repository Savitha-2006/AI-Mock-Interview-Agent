"""
Interactive Plotly charts for the AI Mock Interview Agent dashboard.
"""

try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    PLOTLY_OK = True
except ImportError:
    PLOTLY_OK = False

try:
    import pandas as pd
    PANDAS_OK = True
except ImportError:
    PANDAS_OK = False

try:
    import numpy as np
    NUMPY_OK = True
except ImportError:
    import random as _r
    class _FakeNp:
        def random(self): return self
        def rand(self, *a):
            import random
            r = a[0] if a else 1
            c = a[1] if len(a)>1 else 1
            return [[round(random.uniform(5,9),1) for _ in range(c)] for _ in range(r)]
        def randn(self, *a): return 0
        def randint(self, lo, hi): return __import__('random').randint(lo, hi-1)
        def seed(self, s): __import__('random').seed(s)
    np = _FakeNp()
    NUMPY_OK = False
from datetime import datetime, timedelta
import json


def _no_plotly():
    """Return a stub figure when plotly isn't installed."""
    class _Stub:
        def update_layout(self, **k): return self
        def update_traces(self, **k): return self
        def add_trace(self, *a): return self
        def add_hline(self, **k): return self
    return _Stub()


def _guard():
    """Raise friendly error if plotly missing."""
    if not PLOTLY_OK:
        raise ImportError("plotly not installed. Run: pip install plotly")


# ── Shared theme ───────────────────────────────────────────────────────────────

LAYOUT_DEFAULTS = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color="rgba(255,255,255,0.85)"),
    margin=dict(l=20, r=20, t=40, b=20),
    showlegend=True,
    legend=dict(
        bgcolor="rgba(255,255,255,0.05)",
        bordercolor="rgba(255,255,255,0.1)",
        borderwidth=1,
        font=dict(size=11),
    ),
)

COLORS = {
    "primary":   "#6C63FF",
    "secondary": "#4ECDC4",
    "accent":    "#FF6B6B",
    "warning":   "#FFD43B",
    "success":   "#51CF66",
    "gradient":  ["#6C63FF", "#4ECDC4", "#FF6B6B", "#FFD43B", "#51CF66"],
}

AXIS_STYLE = dict(
    gridcolor="rgba(255,255,255,0.08)",
    linecolor="rgba(255,255,255,0.15)",
    tickfont=dict(size=11, color="rgba(255,255,255,0.65)"),
    title_font=dict(size=12),
)


def _apply_defaults(fig):
    fig.update_layout(**LAYOUT_DEFAULTS)
    return fig


# ── 1. Overall performance line chart ─────────────────────────────────────────

def overall_performance_chart(scores: list) -> go.Figure:
    """Line chart of overall score over time."""
    if not scores:
        scores = _demo_score_history()

    df = pd.DataFrame(scores)
    if "started_at" not in df.columns:
        df["started_at"] = [
            (datetime.now() - timedelta(days=len(scores) - i)).strftime("%Y-%m-%d")
            for i in range(len(scores))
        ]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["started_at"], y=df.get("overall_score", df.get("overall", [])),
        mode="lines+markers",
        name="Overall Score",
        line=dict(color=COLORS["primary"], width=3, shape="spline"),
        marker=dict(size=8, color=COLORS["primary"],
                    line=dict(width=2, color="white")),
        fill="tozeroy",
        fillcolor="rgba(108,99,255,0.12)",
    ))
    fig.add_trace(go.Scatter(
        x=df["started_at"], y=df.get("technical_score", [5]*len(df)),
        mode="lines+markers",
        name="Technical",
        line=dict(color=COLORS["secondary"], width=2, dash="dot", shape="spline"),
        marker=dict(size=6, color=COLORS["secondary"]),
    ))
    fig.update_layout(
        title=dict(text="📈 Performance Over Time", font=dict(size=16)),
        xaxis=dict(title="Date", **AXIS_STYLE),
        yaxis=dict(title="Score (/10)", range=[0, 10.5], **AXIS_STYLE),
        hovermode="x unified",
    )
    return _apply_defaults(fig)


# ── 2. Technical vs HR bar chart ──────────────────────────────────────────────

def technical_hr_bar_chart(scores: list) -> go.Figure:
    if not scores:
        scores = _demo_score_history()

    df = pd.DataFrame(scores)
    categories = ["Technical", "Communication", "Confidence", "Grammar"]
    tech_vals  = [
        df.get("technical_score", pd.Series([7])).mean(),
        df.get("communication_score", pd.Series([6])).mean(),
        df.get("confidence_score", pd.Series([6.5])).mean(),
        df.get("grammar_score", pd.Series([7.5])).mean(),
    ]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=categories,
        y=[round(v, 2) if not pd.isna(v) else 5.0 for v in tech_vals],
        marker=dict(
            color=COLORS["gradient"][:4],
            line=dict(width=0),
        ),
        text=[f"{v:.1f}" if not pd.isna(v) else "5.0" for v in tech_vals],
        textposition="outside",
        textfont=dict(color="white", size=13, family="Inter"),
    ))
    fig.update_layout(
        title=dict(text="📊 Score Breakdown", font=dict(size=16)),
        xaxis=dict(**AXIS_STYLE),
        yaxis=dict(title="Average Score (/10)", range=[0, 11], **AXIS_STYLE),
        showlegend=False,
        bargap=0.35,
    )
    return _apply_defaults(fig)


# ── 3. Skill distribution pie chart ───────────────────────────────────────────

def skill_distribution_pie(skills: list) -> go.Figure:
    if not skills:
        skills = ["Python", "Data Structures", "SQL", "Communication", "System Design"]

    # Simple equal distribution for visual demo; real usage passes real weights
    values = [100 // len(skills) + (1 if i < 100 % len(skills) else 0)
              for i in range(len(skills))]

    fig = go.Figure(go.Pie(
        labels=skills,
        values=values,
        hole=0.5,
        marker=dict(
            colors=COLORS["gradient"] * ((len(skills) // 5) + 1),
            line=dict(color="rgba(0,0,0,0.3)", width=2),
        ),
        textfont=dict(size=12),
        hovertemplate="%{label}<extra></extra>",
    ))
    fig.update_layout(
        title=dict(text="🥧 Skill Distribution", font=dict(size=16)),
        legend=dict(orientation="v"),
    )
    return _apply_defaults(fig)


# ── 4. Radar chart ────────────────────────────────────────────────────────────

def radar_chart(scores: dict) -> go.Figure:
    categories = ["Technical", "Communication", "Confidence", "Grammar", "Problem Solving"]
    values = [
        scores.get("technical_score", 6),
        scores.get("communication_score", 6),
        scores.get("confidence_score", 6),
        scores.get("grammar_score", 7),
        scores.get("overall_score", 6.5),
    ]
    # Close the polygon
    cats_closed   = categories + [categories[0]]
    values_closed = values + [values[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_closed,
        theta=cats_closed,
        fill="toself",
        fillcolor="rgba(108,99,255,0.2)",
        line=dict(color=COLORS["primary"], width=2),
        marker=dict(size=6, color=COLORS["primary"]),
        name="Your Score",
    ))
    # Ideal reference line
    ideal = [8] * len(cats_closed)
    fig.add_trace(go.Scatterpolar(
        r=ideal,
        theta=cats_closed,
        fill="toself",
        fillcolor="rgba(78,205,196,0.05)",
        line=dict(color=COLORS["secondary"], width=1, dash="dash"),
        name="Target (8/10)",
    ))
    fig.update_layout(
        title=dict(text="🕸️ Skill Radar", font=dict(size=16)),
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(
                visible=True, range=[0, 10],
                gridcolor="rgba(255,255,255,0.1)",
                linecolor="rgba(255,255,255,0.1)",
                tickfont=dict(size=9, color="rgba(255,255,255,0.4)"),
            ),
            angularaxis=dict(
                gridcolor="rgba(255,255,255,0.1)",
                linecolor="rgba(255,255,255,0.15)",
            ),
        ),
    )
    return _apply_defaults(fig)


# ── 5. Weekly interview trend ─────────────────────────────────────────────────

def weekly_trend_chart(interviews: list) -> go.Figure:
    # Build last-7-days counts
    days = [(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            for i in range(6, -1, -1)]
    counts = {d: 0 for d in days}

    for iv in interviews:
        date = iv.get("started_at", "")[:10]
        if date in counts:
            counts[date] += 1

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=list(counts.keys()),
        y=list(counts.values()),
        marker=dict(
            color=list(counts.values()),
            colorscale=[[0, "rgba(108,99,255,0.3)"], [1, "#6C63FF"]],
            line=dict(width=0),
        ),
        text=list(counts.values()),
        textposition="outside",
        textfont=dict(color="white"),
    ))
    fig.update_layout(
        title=dict(text="📅 Weekly Interview Activity", font=dict(size=16)),
        xaxis=dict(title="Date", **AXIS_STYLE),
        yaxis=dict(title="Interviews", **AXIS_STYLE, dtick=1),
        showlegend=False,
        bargap=0.3,
    )
    return _apply_defaults(fig)


# ── 6. Score history line ─────────────────────────────────────────────────────

def score_history_chart(scores: list) -> go.Figure:
    if not scores:
        scores = _demo_score_history()

    df = pd.DataFrame(scores)
    x  = list(range(1, len(df) + 1))

    fig = go.Figure()
    for col, name, color in [
        ("overall_score",       "Overall",       COLORS["primary"]),
        ("technical_score",     "Technical",     COLORS["secondary"]),
        ("communication_score", "Communication", COLORS["accent"]),
    ]:
        y = df.get(col, pd.Series([5] * len(df))).fillna(5).tolist()
        fig.add_trace(go.Scatter(
            x=x, y=y, mode="lines+markers",
            name=name,
            line=dict(color=color, width=2, shape="spline"),
            marker=dict(size=7, color=color),
        ))
    fig.add_hline(y=7, line_dash="dash", line_color="rgba(255,212,59,0.5)",
                  annotation_text="Target: 7", annotation_font_size=10)
    fig.update_layout(
        title=dict(text="📉 Score History", font=dict(size=16)),
        xaxis=dict(title="Interview #", **AXIS_STYLE),
        yaxis=dict(title="Score (/10)", range=[0, 10.5], **AXIS_STYLE),
        hovermode="x unified",
    )
    return _apply_defaults(fig)


# ── 7. Time spent per interview ───────────────────────────────────────────────

def time_spent_chart(interviews: list) -> go.Figure:
    if not interviews:
        interviews = [{"id": i, "time_limit": 20, "interview_type": "Technical"}
                      for i in range(1, 6)]

    ids    = [f"#{iv['id']}" for iv in interviews[-10:]]
    limits = [iv.get("time_limit", 20) for iv in interviews[-10:]]
    actual = [max(5, tl - np.random.randint(0, 5)) for tl in limits]  # simulate

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Time Limit (min)", x=ids, y=limits,
                         marker_color="rgba(255,255,255,0.15)"))
    fig.add_trace(go.Bar(name="Time Used (min)",  x=ids, y=actual,
                         marker_color=COLORS["primary"]))
    fig.update_layout(
        title=dict(text="⏱️ Time Spent Per Interview", font=dict(size=16)),
        xaxis=dict(title="Interview", **AXIS_STYLE),
        yaxis=dict(title="Minutes", **AXIS_STYLE),
        barmode="overlay",
    )
    return _apply_defaults(fig)


# ── 8. Question accuracy donut ─────────────────────────────────────────────────

def question_accuracy_chart(scores: list) -> go.Figure:
    if not scores:
        correct, partial, wrong = 6, 3, 1
    else:
        correct = sum(1 for s in scores if s.get("overall_score", 0) >= 7)
        partial = sum(1 for s in scores if 4 <= s.get("overall_score", 0) < 7)
        wrong   = sum(1 for s in scores if s.get("overall_score", 0) < 4)

    fig = go.Figure(go.Pie(
        labels=["Correct (≥7)", "Partial (4-7)", "Needs Work (<4)"],
        values=[correct, partial, wrong],
        hole=0.6,
        marker=dict(colors=[COLORS["success"], COLORS["warning"], COLORS["accent"]],
                    line=dict(color="rgba(0,0,0,0.3)", width=2)),
        textinfo="label+percent",
        textfont=dict(size=11),
    ))
    fig.update_layout(
        title=dict(text="🎯 Question Accuracy", font=dict(size=16)),
    )
    return _apply_defaults(fig)


# ── 9. Performance heatmap ────────────────────────────────────────────────────

def performance_heatmap(scores: list) -> go.Figure:
    metrics = ["Technical", "Communication", "Confidence", "Grammar", "Overall"]
    n       = max(len(scores), 5)
    labels  = [f"I{i+1}" for i in range(min(n, len(scores)) if scores else 5)]

    if scores:
        keys = ["technical_score", "communication_score", "confidence_score",
                "grammar_score", "overall_score"]
        z = [[s.get(k, 5) for s in scores[:len(labels)]] for k in keys]
    else:
        np.random.seed(42)
        z = (np.random.rand(5, 5) * 4 + 5).round(1).tolist()
        labels = [f"I{i+1}" for i in range(5)]

    fig = go.Figure(go.Heatmap(
        z=z,
        x=labels,
        y=metrics,
        colorscale=[[0, "#FF6B6B"], [0.5, "#FFD43B"], [1, "#51CF66"]],
        zmin=0, zmax=10,
        text=[[f"{v:.1f}" for v in row] for row in z],
        texttemplate="%{text}",
        textfont=dict(size=11),
        hoverongaps=False,
        colorbar=dict(
            tickfont=dict(color="rgba(255,255,255,0.7)"),
            outlinecolor="rgba(255,255,255,0.1)",
        ),
    ))
    fig.update_layout(
        title=dict(text="🌡️ Performance Heatmap", font=dict(size=16)),
        xaxis=dict(title="Interview", **AXIS_STYLE),
        yaxis=dict(**AXIS_STYLE),
    )
    return _apply_defaults(fig)


# ── 10. Gauge chart for single score ─────────────────────────────────────────

def score_gauge(score: float, title: str = "Overall Score") -> go.Figure:
    color = "#51CF66" if score >= 7 else "#FFD43B" if score >= 5 else "#FF6B6B"
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        delta=dict(reference=7, valueformat=".1f"),
        number=dict(suffix="/10", font=dict(size=36, color=color)),
        title=dict(text=title, font=dict(size=14, color="rgba(255,255,255,0.8)")),
        gauge=dict(
            axis=dict(range=[0, 10], tickcolor="rgba(255,255,255,0.4)"),
            bar=dict(color=color),
            bgcolor="rgba(255,255,255,0.05)",
            borderwidth=1,
            bordercolor="rgba(255,255,255,0.15)",
            steps=[
                dict(range=[0, 4],  color="rgba(255,107,107,0.15)"),
                dict(range=[4, 7],  color="rgba(255,212,59,0.15)"),
                dict(range=[7, 10], color="rgba(81,207,102,0.15)"),
            ],
            threshold=dict(
                line=dict(color="white", width=2),
                thickness=0.75,
                value=7,
            ),
        ),
    ))
    fig.update_layout(height=220, **LAYOUT_DEFAULTS)
    return fig


# ── Demo data ─────────────────────────────────────────────────────────────────

def _demo_score_history():
    np.random.seed(0)
    return [
        {
            "overall_score":       round(max(1, min(10, 5 + i * 0.3 + np.random.randn() * 0.8)), 2),
            "technical_score":     round(max(1, min(10, 4.5 + i * 0.25 + np.random.randn())), 2),
            "communication_score": round(max(1, min(10, 5.5 + i * 0.2 + np.random.randn() * 0.6)), 2),
            "grammar_score":       round(max(1, min(10, 6 + np.random.randn() * 0.5)), 2),
            "confidence_score":    round(max(1, min(10, 5 + i * 0.15 + np.random.randn() * 0.7)), 2),
            "started_at":          (datetime.now() - timedelta(days=10 - i)).strftime("%Y-%m-%d"),
        }
        for i in range(10)
    ]
