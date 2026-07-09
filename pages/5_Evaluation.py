"""
Post-interview evaluation page — per-question scores, feedback, final summary.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import json
import database as db
import charts as ch
from utils import apply_custom_css, score_color, score_emoji, score_class, render_progress_ring, confetti_animation

st.set_page_config(page_title="Evaluation · AI Interview", page_icon="📝", layout="wide")
apply_custom_css()

if "user" not in st.session_state:
    st.warning("Please log in first.")
    st.stop()

user        = st.session_state["user"]
evaluations = st.session_state.get("evaluations", {})
questions   = st.session_state.get("current_questions", [])
answers     = st.session_state.get("answers", {})
iid         = st.session_state.get("current_interview_id")

if not evaluations:
    st.markdown("""
    <div class="toast-warning" style="text-align:center;padding:32px;">
        <h3 style="color:white;">No evaluation data found.</h3>
        <p style="color:rgba(255,255,255,0.5);">Complete an interview to see results.</p>
    </div>""", unsafe_allow_html=True)
    if st.button("🎯 Start New Interview"):
        st.switch_page("pages/3_Interview_Selection.py")
    st.stop()

# ── Aggregate scores ───────────────────────────────────────────────────────────
all_scores = [ev["scores"] for ev in evaluations.values()]
def avg(key): return round(sum(s.get(key,0) for s in all_scores) / len(all_scores), 1)

agg = {
    "overall":       avg("overall"),
    "technical":     avg("technical"),
    "communication": avg("communication"),
    "confidence":    avg("confidence"),
    "grammar":       avg("grammar"),
}

# Trigger confetti for high scores
if agg["overall"] >= 7:
    confetti_animation()

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown(f"""
<h1 style="font-size:1.9rem;font-weight:800;color:white;margin-bottom:4px;">
    📝 Interview Evaluation
</h1>
<p style="color:rgba(255,255,255,0.5);margin-bottom:24px;">
    {st.session_state.get('interview_type','Interview')} ·
    {st.session_state.get('interview_difficulty','Intermediate')} ·
    {len(questions)} questions
</p>
<hr style="border:none;height:1px;
           background:linear-gradient(90deg,transparent,#6C63FF,#4ECDC4,transparent);
           margin-bottom:28px;">
""", unsafe_allow_html=True)

# ── Score overview cards ───────────────────────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)
cards = [
    (c1, "Overall",       agg["overall"],       "#6C63FF"),
    (c2, "Technical",     agg["technical"],      "#4ECDC4"),
    (c3, "Communication", agg["communication"],  "#FF6B6B"),
    (c4, "Confidence",    agg["confidence"],     "#FFD43B"),
    (c5, "Grammar",       agg["grammar"],        "#51CF66"),
]
for col, label, val, color in cards:
    col.markdown(f"""
    <div style="background:rgba(255,255,255,0.05);border:1px solid {color}44;
                border-radius:14px;padding:16px;text-align:center;">
        <div style="font-size:2rem;font-weight:800;color:{color};">{val}</div>
        <div style="font-size:0.75rem;color:rgba(255,255,255,0.5);
                    text-transform:uppercase;letter-spacing:1px;margin-top:4px;">
            {label}
        </div>
        <div style="font-size:1.2rem;margin-top:4px;">{score_emoji(val)}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<div style='margin-top:24px;'></div>", unsafe_allow_html=True)

# ── Charts ─────────────────────────────────────────────────────────────────────
ch_left, ch_right = st.columns(2)
with ch_left:
    st.plotly_chart(ch.radar_chart({
        "overall_score":       agg["overall"],
        "technical_score":     agg["technical"],
        "communication_score": agg["communication"],
        "confidence_score":    agg["confidence"],
        "grammar_score":       agg["grammar"],
    }), use_container_width=True)
with ch_right:
    st.plotly_chart(ch.score_gauge(agg["overall"], "Overall Score"), use_container_width=True)

st.markdown("---")

# ── Per-question breakdown ─────────────────────────────────────────────────────
st.markdown("### 🔍 Question-by-Question Breakdown")

for idx, q in enumerate(questions):
    ev = evaluations.get(idx, {})
    if not ev:
        continue
    scores  = ev.get("scores", {})
    overall = scores.get("overall", 0)
    ans     = answers.get(idx, "_No answer provided._")

    with st.expander(
        f"Q{idx+1}  {score_emoji(overall)} Score: {overall}/10 — "
        f"{q['question'][:70]}{'…' if len(q['question'])>70 else ''}",
        expanded=(idx == 0),
    ):
        qa_left, qa_right = st.columns([3, 2])

        with qa_left:
            st.markdown(f"""
            <div class="question-box" style="margin-bottom:12px;">
                <div style="color:rgba(255,255,255,0.5);font-size:0.78rem;margin-bottom:6px;">
                    QUESTION
                </div>
                <p style="color:white;font-size:0.95rem;line-height:1.6;margin:0;">
                    {q['question']}
                </p>
            </div>""", unsafe_allow_html=True)

            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.1);
                        border-radius:12px;padding:14px;margin-bottom:12px;">
                <div style="color:rgba(255,255,255,0.5);font-size:0.78rem;margin-bottom:6px;">
                    YOUR ANSWER
                </div>
                <p style="color:rgba(255,255,255,0.85);font-size:0.9rem;line-height:1.6;margin:0;">
                    {ans if ans else '<i>No answer provided</i>'}
                </p>
            </div>""", unsafe_allow_html=True)

            st.markdown(f"""
            <div class="toast-info">
                <b>🤖 AI Feedback:</b><br>
                {ev.get('feedback', 'No feedback available.')}
            </div>""", unsafe_allow_html=True)

        with qa_right:
            # Score rings
            ring_cols = st.columns(2)
            ring_data = [
                (scores.get("overall", 0),       "Overall",  "#6C63FF"),
                (scores.get("technical", 0),      "Tech",     "#4ECDC4"),
                (scores.get("communication", 0),  "Comm.",    "#FF6B6B"),
                (scores.get("confidence", 0),     "Confid.",  "#FFD43B"),
            ]
            for ri, (sc, lb, cl) in enumerate(ring_data):
                ring_cols[ri % 2].markdown(
                    render_progress_ring(sc, 10, 90, lb, cl),
                    unsafe_allow_html=True
                )

            # Strengths & improvements
            if ev.get("strengths"):
                st.markdown("**✅ Strengths**")
                for s in ev["strengths"]:
                    st.markdown(f"<span style='color:#51CF66;font-size:0.82rem;'>• {s}</span>",
                                unsafe_allow_html=True)
            if ev.get("improvements"):
                st.markdown("**🔧 Improve**")
                for imp in ev["improvements"]:
                    st.markdown(f"<span style='color:#FFD43B;font-size:0.82rem;'>• {imp}</span>",
                                unsafe_allow_html=True)
            if ev.get("suggestions"):
                st.markdown("**💡 Suggestions**")
                for sug in ev["suggestions"]:
                    st.markdown(f"<span style='color:#a8a4ff;font-size:0.82rem;'>→ {sug}</span>",
                                unsafe_allow_html=True)

st.markdown("---")

# ── Generate final report ──────────────────────────────────────────────────────
st.markdown("### 📊 Generate Final Report")
col_l, col_btn, col_r = st.columns([1, 2, 1])
with col_btn:
    if st.button("📋 Generate Full Report & PDF", use_container_width=True, type="primary"):
        with st.spinner("Generating comprehensive report with AI…"):
            try:
                from evaluation import generate_final_report
                report = generate_final_report(iid, user["id"])
                st.session_state["final_report"] = report
                st.success("✅ Report generated!")
                st.switch_page("pages/6_Report.py")
            except Exception as e:
                st.error(f"Error generating report: {e}")

st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)
col_l2, col_btn2, col_r2 = st.columns([1, 2, 1])
with col_btn2:
    if st.button("🔄 Start New Interview", use_container_width=True):
        for key in ["current_interview_id","current_questions","current_q_index",
                    "answers","evaluations","interview_started","interview_start_time"]:
            st.session_state.pop(key, None)
        st.switch_page("pages/3_Interview_Selection.py")
