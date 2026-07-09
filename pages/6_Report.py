"""
Final report page — detailed AI report with PDF and CSV download.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import json
import pandas as pd
import database as db
import charts as ch
from utils import apply_custom_css, score_color, score_emoji, render_progress_ring, confetti_animation

st.set_page_config(page_title="Final Report · AI Interview", page_icon="📋", layout="wide")
apply_custom_css()

if "user" not in st.session_state:
    st.warning("Please log in first.")
    st.stop()

user    = st.session_state["user"]
user_id = user["id"]

# ── Load report data ───────────────────────────────────────────────────────────
report = st.session_state.get("final_report")
iid    = st.session_state.get("current_interview_id")

# Fallback: load latest report from DB
if not report and user_id:
    reports = db.get_user_reports(user_id)
    if reports:
        report = reports[0]
        iid    = report.get("interview_id")

if not report:
    st.markdown("""
    <div class="toast-warning" style="text-align:center;padding:32px;">
        <h3 style="color:white;">No report available yet.</h3>
        <p style="color:rgba(255,255,255,0.5);">Complete an interview to generate your report.</p>
    </div>""", unsafe_allow_html=True)
    if st.button("🎯 Start Interview"):
        st.switch_page("pages/3_Interview_Selection.py")
    st.stop()

# Parse JSON fields if stored as strings
def _parse(field, default):
    val = report.get(field, default)
    if isinstance(val, str):
        try: return json.loads(val)
        except: return [val] if val else default
    return val if val else default

strengths    = _parse("strengths",    [])
weaknesses   = _parse("weaknesses",   [])
resources    = _parse("recommended_resources", [])
next_steps   = _parse("next_steps",   [])

overall      = float(report.get("overall_score", 0))
technical    = float(report.get("technical_score", 0))
hr_score     = float(report.get("hr_score", report.get("communication_score", 0)))
comm         = float(report.get("communication_score", 0))
problem_solv = float(report.get("problem_solving", 0))
confidence   = float(report.get("confidence", report.get("confidence_score", 0)))

readiness    = report.get("estimated_readiness", "needs improvement")
readiness_map = {
    "not ready":       ("🔴", "#FF6B6B"),
    "needs improvement": ("🟡", "#FFD43B"),
    "almost ready":    ("🟠", "#FF9F43"),
    "ready":           ("🟢", "#51CF66"),
}
r_icon, r_color = readiness_map.get(readiness, ("🟡", "#FFD43B"))

if overall >= 7:
    confetti_animation()

# ── Header ─────────────────────────────────────────────────────────────────────
interview = db.get_interview(iid) if iid else {}
st.markdown(f"""
<h1 style="font-size:1.9rem;font-weight:800;color:white;margin-bottom:4px;">
    📋 Final Interview Report
</h1>
<p style="color:rgba(255,255,255,0.5);margin-bottom:8px;">
    {interview.get('interview_type','—')} · {interview.get('difficulty','—')} ·
    {interview.get('started_at','')[:10]}
</p>
<div style="display:inline-flex;align-items:center;gap:8px;
            background:{r_color}22;border:1px solid {r_color}55;
            border-radius:20px;padding:4px 14px;margin-bottom:20px;">
    <span>{r_icon}</span>
    <span style="color:{r_color};font-weight:600;font-size:0.9rem;">
        {readiness.replace('_',' ').title()}
    </span>
</div>
<hr style="border:none;height:1px;
           background:linear-gradient(90deg,transparent,#6C63FF,#4ECDC4,transparent);
           margin-bottom:28px;">
""", unsafe_allow_html=True)

# ── Score rings ────────────────────────────────────────────────────────────────
st.markdown("### 🎯 Performance Scores")
ring_cols = st.columns(6)
ring_data = [
    (overall,      "Overall",      "#6C63FF"),
    (technical,    "Technical",    "#4ECDC4"),
    (hr_score,     "HR",           "#FF6B6B"),
    (comm,         "Comm.",        "#FFD43B"),
    (problem_solv, "Problem Solv.","#51CF66"),
    (confidence,   "Confidence",   "#FF9F43"),
]
for col, (val, label, color) in zip(ring_cols, ring_data):
    col.markdown(render_progress_ring(val, 10, 100, label, color), unsafe_allow_html=True)

st.markdown("<div style='margin-top:20px;'></div>", unsafe_allow_html=True)

# ── Gauge + radar ──────────────────────────────────────────────────────────────
g_left, g_right = st.columns(2)
with g_left:
    st.plotly_chart(ch.score_gauge(overall, "Overall Performance"), use_container_width=True)
with g_right:
    st.plotly_chart(ch.radar_chart({
        "overall_score":       overall,
        "technical_score":     technical,
        "communication_score": comm,
        "confidence_score":    confidence,
        "grammar_score":       report.get("grammar_score", 6.5),
    }), use_container_width=True)

# ── Summary ────────────────────────────────────────────────────────────────────
if report.get("summary") or report.get("executive_summary"):
    st.markdown("### 📝 Executive Summary")
    st.markdown(f"""
    <div class="glass-card">
        <p style="color:rgba(255,255,255,0.85);font-size:0.95rem;line-height:1.7;margin:0;">
            {report.get('summary') or report.get('executive_summary','')}
        </p>
    </div>""", unsafe_allow_html=True)

# ── Strengths & weaknesses ─────────────────────────────────────────────────────
sw_left, sw_right = st.columns(2)

with sw_left:
    st.markdown("### ✅ Strengths")
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    if strengths:
        for s in strengths:
            st.markdown(f"""
            <div style="display:flex;gap:10px;margin-bottom:10px;align-items:flex-start;">
                <span style="color:#51CF66;font-size:1.1rem;">✓</span>
                <span style="color:rgba(255,255,255,0.85);font-size:0.9rem;">{s}</span>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown('<p style="color:rgba(255,255,255,0.4);">No strengths identified.</p>',
                    unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with sw_right:
    st.markdown("### ⚠️ Areas for Improvement")
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    if weaknesses:
        for w in weaknesses:
            st.markdown(f"""
            <div style="display:flex;gap:10px;margin-bottom:10px;align-items:flex-start;">
                <span style="color:#FFD43B;font-size:1.1rem;">△</span>
                <span style="color:rgba(255,255,255,0.85);font-size:0.9rem;">{w}</span>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown('<p style="color:rgba(255,255,255,0.4);">No weaknesses identified.</p>',
                    unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Improvement plan ──────────────────────────────────────────────────────────
if report.get("improvement_plan"):
    st.markdown("### 📋 Improvement Plan")
    st.markdown(f"""
    <div class="glass-card">
        <p style="color:rgba(255,255,255,0.85);font-size:0.9rem;line-height:1.7;margin:0;">
            {report['improvement_plan']}
        </p>
    </div>""", unsafe_allow_html=True)

# ── Next steps ────────────────────────────────────────────────────────────────
if next_steps:
    st.markdown("### 🚀 Next Steps")
    ns_cols = st.columns(min(len(next_steps), 3))
    for col, (i, step) in zip(ns_cols, enumerate(next_steps, 1)):
        col.markdown(f"""
        <div class="glass-card" style="text-align:center;padding:16px;">
            <div style="font-size:1.8rem;font-weight:800;color:#6C63FF;margin-bottom:6px;">
                {i}
            </div>
            <p style="color:rgba(255,255,255,0.8);font-size:0.85rem;margin:0;">{step}</p>
        </div>""", unsafe_allow_html=True)

# ── Resources ─────────────────────────────────────────────────────────────────
if resources:
    st.markdown("### 📚 Recommended Resources")
    for r in resources:
        if isinstance(r, dict):
            type_emoji = {"book": "📖", "course": "🎓", "website": "🌐"}.get(
                r.get("type",""), "📌")
            st.markdown(f"""
            <div class="glass-card" style="padding:14px 18px;">
                <div style="display:flex;align-items:center;gap:10px;">
                    <span style="font-size:1.4rem;">{type_emoji}</span>
                    <div>
                        <div style="color:white;font-weight:600;font-size:0.92rem;">
                            {r.get('title','')}
                        </div>
                        <div style="color:rgba(255,255,255,0.5);font-size:0.8rem;">
                            {r.get('description','')}
                        </div>
                    </div>
                </div>
            </div>""", unsafe_allow_html=True)

# ── Motivational message ──────────────────────────────────────────────────────
if report.get("motivational_message"):
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,rgba(108,99,255,0.15),rgba(78,205,196,0.1));
                border:1px solid rgba(108,99,255,0.3);border-radius:16px;
                padding:24px;text-align:center;margin:24px 0;">
        <div style="font-size:2rem;margin-bottom:8px;">💪</div>
        <p style="color:white;font-size:1rem;font-style:italic;margin:0;">
            "{report['motivational_message']}"
        </p>
    </div>""", unsafe_allow_html=True)

# ── Downloads ─────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### 📥 Download Report")
dl_left, dl_right = st.columns(2)

with dl_left:
    if st.button("📄 Download PDF Report", use_container_width=True, type="primary"):
        with st.spinner("Generating PDF…"):
            try:
                from report import generate_pdf_report
                scores_db = db.get_interview_scores(iid) if iid else []
                pdf_path  = generate_pdf_report(
                    user=user,
                    interview=interview,
                    report=report,
                    scores=scores_db,
                )
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        label="⬇ Click to Download PDF",
                        data=f.read(),
                        file_name=os.path.basename(pdf_path),
                        mime="application/pdf",
                        use_container_width=True,
                    )
                st.success("PDF generated!")
            except Exception as e:
                st.error(f"PDF error: {e}")

with dl_right:
    # CSV download
    csv_data = {
        "Metric":  ["Overall","Technical","HR","Communication","Problem Solving","Confidence"],
        "Score":   [overall, technical, hr_score, comm, problem_solv, confidence],
        "Max":     [10, 10, 10, 10, 10, 10],
    }
    df_csv = pd.DataFrame(csv_data)
    st.download_button(
        label="📊 Download CSV Report",
        data=df_csv.to_csv(index=False),
        file_name=f"interview_report_{user_id}.csv",
        mime="text/csv",
        use_container_width=True,
    )

st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)
if st.button("🔄 Start New Interview", use_container_width=True):
    for key in ["current_interview_id","current_questions","current_q_index",
                "answers","evaluations","interview_started","interview_start_time","final_report"]:
        st.session_state.pop(key, None)
    st.switch_page("pages/3_Interview_Selection.py")
