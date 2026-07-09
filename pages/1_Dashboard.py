"""
Dashboard page — performance overview, charts, achievements.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import pandas as pd
import json
from datetime import datetime

import database as db
import charts as ch
from utils import apply_custom_css, render_metric_card, render_progress_ring, get_level

st.set_page_config(page_title="Dashboard · AI Interview", page_icon="📊", layout="wide")
apply_custom_css()

# ── Auth guard ─────────────────────────────────────────────────────────────────
if "user" not in st.session_state:
    st.warning("Please log in first.")
    st.stop()

user    = st.session_state["user"]
user_id = user["id"]

# ── Load data ──────────────────────────────────────────────────────────────────
stats        = db.get_user_stats(user_id)
interviews   = db.get_user_interviews(user_id)
user_scores  = db.get_user_scores(user_id)
achievements = db.get_user_achievements(user_id)

level, level_emoji = get_level(stats["overall_score"])

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="display:flex;align-items:center;justify-content:space-between;
            padding:20px 0 8px 0;">
    <div>
        <h1 style="margin:0;font-size:1.9rem;font-weight:800;color:white;">
            👋 Welcome back, {user['name'].split()[0]}!
        </h1>
        <p style="margin:4px 0 0 0;color:rgba(255,255,255,0.55);font-size:0.95rem;">
            {datetime.now().strftime("%A, %d %B %Y")} · Level: {level_emoji} {level}
        </p>
    </div>
    <div style="text-align:right;">
        <div style="font-size:2rem;">{level_emoji}</div>
        <div style="color:rgba(255,255,255,0.5);font-size:0.8rem;">{level}</div>
    </div>
</div>
<hr style="border:none;height:1px;
           background:linear-gradient(90deg,transparent,#6C63FF,#4ECDC4,transparent);
           margin:8px 0 24px 0;">
""", unsafe_allow_html=True)

# ── KPI cards ──────────────────────────────────────────────────────────────────
c1, c2, c3, c4, c5, c6 = st.columns(6)
cards = [
    (c1, "🎯", stats["total_interviews"],               "Total Interviews"),
    (c2, "💻", f"{stats['technical_score']:.1f}/10",    "Technical Score"),
    (c3, "🗣️", f"{stats['communication_score']:.1f}/10","HR Score"),
    (c4, "⭐", f"{stats['overall_score']:.1f}/10",      "Overall Score"),
    (c5, "📈", level,                                    "Current Level"),
    (c6, "📅", stats["today_interviews"],               "Today's Sessions"),
]
for col, icon, val, label in cards:
    col.markdown(render_metric_card(icon, val, label), unsafe_allow_html=True)

st.markdown("<div style='margin-top:24px;'></div>", unsafe_allow_html=True)

# ── Progress rings + quick stats ───────────────────────────────────────────────
col_rings, col_quick = st.columns([2, 3])

with col_rings:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("#### 🎯 Score Breakdown")
    ring_cols = st.columns(3)
    ring_data = [
        (stats["overall_score"],       "Overall",       "#6C63FF"),
        (stats["technical_score"],     "Technical",     "#4ECDC4"),
        (stats["communication_score"], "Communication", "#FF6B6B"),
    ]
    for rc, (score, label, color) in zip(ring_cols, ring_data):
        rc.markdown(
            render_progress_ring(score, 10, 110, label, color),
            unsafe_allow_html=True
        )
    st.markdown('</div>', unsafe_allow_html=True)

with col_quick:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("#### 📋 Recent Interviews")
    if interviews:
        recent = interviews[:5]
        for iv in recent:
            score = iv.get("total_score", 0)
            color = "#51CF66" if score >= 7 else "#FFD43B" if score >= 5 else "#FF6B6B"
            status_icon = "✅" if iv["status"] == "completed" else "⏳"
            st.markdown(f"""
            <div style="display:flex;align-items:center;justify-content:space-between;
                        padding:8px 12px;border-radius:8px;
                        background:rgba(255,255,255,0.04);margin-bottom:6px;">
                <div>
                    <span style="color:white;font-weight:600;font-size:0.88rem;">
                        {status_icon} {iv['interview_type']} · {iv['difficulty']}
                    </span>
                    <br>
                    <span style="color:rgba(255,255,255,0.45);font-size:0.75rem;">
                        {iv['started_at'][:16]}
                    </span>
                </div>
                <div style="font-weight:800;font-size:1rem;color:{color};">
                    {score:.1f}/10
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="toast-info">
            No interviews yet. Head to <b>Interview Selection</b> to get started!
        </div>""", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)

# ── Charts row 1 ───────────────────────────────────────────────────────────────
ch1, ch2 = st.columns(2)
with ch1:
    st.plotly_chart(
        ch.overall_performance_chart(user_scores),
        use_container_width=True
    )
with ch2:
    st.plotly_chart(
        ch.technical_hr_bar_chart(user_scores),
        use_container_width=True
    )

# ── Charts row 2 ───────────────────────────────────────────────────────────────
ch3, ch4 = st.columns(2)
skills_raw = user.get("skills", "[]")
try:
    skill_list = json.loads(skills_raw) if isinstance(skills_raw, str) else skills_raw
except Exception:
    skill_list = []

with ch3:
    st.plotly_chart(
        ch.skill_distribution_pie(skill_list or ["Python", "SQL", "Communication"]),
        use_container_width=True
    )

avg_scores = {
    "overall_score":       stats["overall_score"],
    "technical_score":     stats["technical_score"],
    "communication_score": stats["communication_score"],
    "confidence_score":    stats["confidence_score"],
    "grammar_score":       7.0,
}
with ch4:
    st.plotly_chart(ch.radar_chart(avg_scores), use_container_width=True)

# ── Charts row 3 ───────────────────────────────────────────────────────────────
ch5, ch6 = st.columns(2)
with ch5:
    st.plotly_chart(ch.weekly_trend_chart(interviews), use_container_width=True)
with ch6:
    st.plotly_chart(ch.score_history_chart(user_scores), use_container_width=True)

# ── Charts row 4 ───────────────────────────────────────────────────────────────
ch7, ch8 = st.columns(2)
with ch7:
    st.plotly_chart(ch.time_spent_chart(interviews), use_container_width=True)
with ch8:
    st.plotly_chart(ch.question_accuracy_chart(user_scores), use_container_width=True)

# ── Full-width heatmap ─────────────────────────────────────────────────────────
st.plotly_chart(ch.performance_heatmap(user_scores), use_container_width=True)

# ── Achievements ───────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### 🏆 Achievements")
if achievements:
    ach_cols = st.columns(min(len(achievements), 4))
    for col, ach in zip(ach_cols, achievements):
        col.markdown(f"""
        <div class="achievement">
            <span style="font-size:1.8rem;">{ach['icon']}</span>
            <div>
                <div style="color:white;font-weight:700;font-size:0.9rem;">{ach['title']}</div>
                <div style="color:rgba(255,255,255,0.55);font-size:0.75rem;">{ach['description']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="toast-info" style="text-align:center;padding:20px;">
        🎯 Complete your first interview to earn achievements!
    </div>""", unsafe_allow_html=True)
