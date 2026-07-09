"""
Interview page — live Q&A with timer, progress bar, per-answer evaluation.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import time
import database as db
from utils import apply_custom_css, format_time, score_color, score_emoji

st.set_page_config(page_title="Interview · AI Interview", page_icon="🎤", layout="wide")
apply_custom_css()

# ── Auth guard ─────────────────────────────────────────────────────────────────
if "user" not in st.session_state:
    st.warning("Please log in first.")
    st.stop()

if not st.session_state.get("interview_started"):
    st.markdown("""
    <div class="toast-info" style="text-align:center;padding:32px;">
        <h3 style="color:white;">No active interview session.</h3>
        <p style="color:rgba(255,255,255,0.5);">Please go to Interview Selection to start.</p>
    </div>""", unsafe_allow_html=True)
    if st.button("🎯 Go to Interview Selection"):
        st.switch_page("pages/3_Interview_Selection.py")
    st.stop()

user        = st.session_state["user"]
questions   = st.session_state["current_questions"]
q_index     = st.session_state.get("current_q_index", 0)
answers     = st.session_state.get("answers", {})
evaluations = st.session_state.get("evaluations", {})
iid         = st.session_state["current_interview_id"]
time_limit  = st.session_state.get("time_limit_sec", 1200)

# Initialise start time
if "interview_start_time" not in st.session_state:
    st.session_state["interview_start_time"] = time.time()

elapsed     = int(time.time() - st.session_state["interview_start_time"])
remaining   = max(0, time_limit - elapsed)
q           = questions[q_index]
total_q     = len(questions)
progress    = (q_index) / total_q

# ── Auto-end on timer expiry ───────────────────────────────────────────────────
if remaining == 0:
    st.warning("⏰ Time's up! Submitting interview…")
    st.session_state["interview_started"] = False
    st.switch_page("pages/5_Evaluation.py")

# ── Header ─────────────────────────────────────────────────────────────────────
header_l, header_c, header_r = st.columns([2, 3, 2])

with header_l:
    st.markdown(f"""
    <div style="color:rgba(255,255,255,0.7);font-size:0.9rem;padding-top:8px;">
        <b style="color:white;">{st.session_state.get('interview_type','Interview')}</b>
        · {st.session_state.get('interview_difficulty','Intermediate')}
    </div>
    """, unsafe_allow_html=True)

with header_c:
    st.markdown(f"""
    <div style="text-align:center;padding-top:4px;">
        <div style="color:rgba(255,255,255,0.5);font-size:0.8rem;">QUESTION</div>
        <div style="color:white;font-size:1.3rem;font-weight:800;">
            {q_index + 1} / {total_q}
        </div>
    </div>
    """, unsafe_allow_html=True)

with header_r:
    timer_class = "timer-danger" if remaining < 120 else "timer-warning" if remaining < 300 else ""
    st.markdown(f"""
    <div class="timer-display {timer_class}" style="font-size:1.4rem;padding:8px 16px;">
        ⏱ {format_time(remaining)}
    </div>
    """, unsafe_allow_html=True)

# Progress bar
st.progress(progress)
st.markdown("<div style='margin-bottom:16px;'></div>", unsafe_allow_html=True)

# ── Main layout ────────────────────────────────────────────────────────────────
left_col, right_col = st.columns([3, 2])

with left_col:
    # Question card
    q_type_badge = {
        "technical":    ("💻", "#6C63FF"),
        "hr":           ("🤝", "#FF6B6B"),
        "behavioral":   ("🧠", "#FFD43B"),
        "coding":       ("⌨️", "#4ECDC4"),
        "system_design":("🏗️", "#51CF66"),
    }.get(q.get("type", "technical").lower(), ("❓", "#888"))

    st.markdown(f"""
    <div class="question-box">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;">
            <span style="font-size:1.3rem;">{q_type_badge[0]}</span>
            <span style="background:rgba(255,255,255,0.08);color:rgba(255,255,255,0.7);
                         padding:3px 12px;border-radius:20px;font-size:0.78rem;
                         border:1px solid rgba(255,255,255,0.12);">
                {q.get('type','technical').replace('_',' ').title()}
            </span>
            <span style="background:rgba(255,255,255,0.05);color:rgba(255,255,255,0.5);
                         padding:3px 12px;border-radius:20px;font-size:0.78rem;">
                {q.get('difficulty','Intermediate')}
            </span>
        </div>
        <p style="color:white;font-size:1.1rem;font-weight:600;line-height:1.6;margin:0;">
            Q{q_index+1}. {q['question']}
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Answer area — prefill if already answered
    prev_answer = answers.get(q_index, "")
    answer_text = st.text_area(
        "✍️ Your Answer",
        value=prev_answer,
        height=220,
        placeholder="Type your answer here… Be as detailed as possible. Use examples.",
        key=f"answer_{q_index}",
    )

    # Tip
    st.markdown("""
    <div class="toast-info" style="font-size:0.82rem;">
        💡 <b>Tip:</b> Use the STAR method (Situation, Task, Action, Result) for behavioural questions.
        For technical answers, walk through your thought process step by step.
    </div>""", unsafe_allow_html=True)

    # Navigation buttons
    st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)
    nav1, nav2, nav3, nav4 = st.columns([1, 1, 1, 1])

    with nav1:
        if q_index > 0:
            if st.button("⬅ Previous", use_container_width=True):
                if answer_text.strip():
                    st.session_state["answers"][q_index] = answer_text
                st.session_state["current_q_index"] = q_index - 1
                st.rerun()

    with nav2:
        if st.button("💾 Save Answer", use_container_width=True):
            if answer_text.strip():
                st.session_state["answers"][q_index] = answer_text
                st.success("Answer saved!")
            else:
                st.warning("Please write an answer first.")

    with nav3:
        if q_index < total_q - 1:
            if st.button("Next ➡", use_container_width=True):
                st.session_state["answers"][q_index] = answer_text
                st.session_state["current_q_index"] = q_index + 1
                st.rerun()

    with nav4:
        if st.button("🏁 Submit All", use_container_width=True, type="primary"):
            st.session_state["answers"][q_index] = answer_text
            # Evaluate all answers
            with st.spinner("🤖 AI is evaluating your answers…"):
                from evaluation import evaluate_answer
                for idx, q_item in enumerate(questions):
                    ans = st.session_state["answers"].get(idx, "")
                    ev  = evaluate_answer(
                        question=q_item,
                        answer_text=ans,
                        interview_id=iid,
                        user_id=user["id"],
                    )
                    st.session_state["evaluations"][idx] = ev
            st.session_state["interview_started"] = False
            st.switch_page("pages/5_Evaluation.py")

with right_col:
    # Question navigator
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("#### 📋 Question Navigator")
    nav_cols = st.columns(5)
    for i, q_item in enumerate(questions):
        has_answer = bool(answers.get(i, "").strip())
        is_current = (i == q_index)
        if is_current:
            bg = "background:rgba(108,99,255,0.4);border:2px solid #6C63FF;"
        elif has_answer:
            bg = "background:rgba(81,207,102,0.2);border:1px solid #51CF66;"
        else:
            bg = "background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.12);"

        nav_cols[i % 5].markdown(f"""
        <div style="{bg}border-radius:8px;padding:6px;text-align:center;
                    margin-bottom:4px;cursor:pointer;font-size:0.85rem;color:white;
                    font-weight:{'800' if is_current else '500'};">
            {i+1}{'✓' if has_answer else ''}
        </div>""", unsafe_allow_html=True)

        if nav_cols[i % 5].button("", key=f"nav_{i}", help=f"Q{i+1}"):
            st.session_state["answers"][q_index] = answer_text
            st.session_state["current_q_index"] = i
            st.rerun()

    answered_count = sum(1 for i in range(total_q) if answers.get(i, "").strip())
    st.markdown(f"""
    <div style="margin-top:12px;text-align:center;color:rgba(255,255,255,0.5);font-size:0.82rem;">
        {answered_count}/{total_q} answered
    </div>""", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Previous evaluation if available
    if q_index in evaluations:
        ev = evaluations[q_index]
        scores = ev["scores"]
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("#### 🤖 AI Feedback (this Q)")
        overall = scores["overall"]
        col_sc, col_fb = st.columns([1, 2])
        col_sc.markdown(f"""
        <div style="text-align:center;padding:12px;">
            <div style="font-size:2.5rem;font-weight:800;color:{score_color(overall)};">
                {overall:.1f}
            </div>
            <div style="color:rgba(255,255,255,0.5);font-size:0.8rem;">Overall</div>
            <div style="font-size:1.5rem;">{score_emoji(overall)}</div>
        </div>""", unsafe_allow_html=True)
        col_fb.markdown(f"""
        <p style="color:rgba(255,255,255,0.8);font-size:0.82rem;line-height:1.5;">
            {ev['feedback']}
        </p>""", unsafe_allow_html=True)

        for label, key in [("Technical","technical"), ("Comm.","communication"),
                           ("Confidence","confidence"), ("Grammar","grammar")]:
            v = scores.get(key, 0)
            pct = int(v * 10)
            color = score_color(v)
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
                <span style="color:rgba(255,255,255,0.6);font-size:0.78rem;width:72px;">{label}</span>
                <div style="flex:1;background:rgba(255,255,255,0.08);border-radius:4px;height:6px;">
                    <div style="width:{pct}%;background:{color};height:6px;border-radius:4px;"></div>
                </div>
                <span style="color:{color};font-size:0.78rem;font-weight:700;">{v:.1f}</span>
            </div>""", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # End interview button
    st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
    if st.button("🚫 End Interview Early", use_container_width=True):
        st.session_state["answers"][q_index] = answer_text
        with st.spinner("Evaluating answers…"):
            from evaluation import evaluate_answer
            for idx, q_item in enumerate(questions):
                ans = st.session_state["answers"].get(idx, "")
                ev  = evaluate_answer(
                    question=q_item,
                    answer_text=ans,
                    interview_id=iid,
                    user_id=user["id"],
                )
                st.session_state["evaluations"][idx] = ev
        st.session_state["interview_started"] = False
        st.switch_page("pages/5_Evaluation.py")

# Auto-refresh every 30s to update timer
st.markdown("""
<script>setTimeout(function(){window.location.reload();}, 30000);</script>
""", unsafe_allow_html=True)
