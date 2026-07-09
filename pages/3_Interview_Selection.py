"""
Interview selection page — type, difficulty, questions count, timer.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import database as db
from utils import apply_custom_css

st.set_page_config(page_title="Select Interview · AI Interview", page_icon="🎯", layout="wide")
apply_custom_css()

if "user" not in st.session_state:
    st.warning("Please log in first.")
    st.stop()

user = st.session_state["user"]

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<h1 style="font-size:1.9rem;font-weight:800;color:white;margin-bottom:4px;">
    🎯 Interview Selection
</h1>
<p style="color:rgba(255,255,255,0.5);margin-bottom:24px;">
    Customise your mock interview session.
</p>
<hr style="border:none;height:1px;
           background:linear-gradient(90deg,transparent,#6C63FF,#4ECDC4,transparent);
           margin-bottom:28px;">
""", unsafe_allow_html=True)

# ── Step 1 · Interview type ────────────────────────────────────────────────────
st.markdown("### Step 1 · Choose Interview Type")

type_cols = st.columns(3)
types = [
    ("💻", "Technical",
     "Algorithms, Data Structures, System Design, Coding, and domain-specific questions.",
     ["#6C63FF", "#4ECDC4"]),
    ("🤝", "HR",
     "Behavioural, situational, communication, and soft-skill questions.",
     ["#FF6B6B", "#FFD43B"]),
    ("🔀", "Mixed",
     "A balanced blend of Technical and HR questions for full-spectrum practice.",
     ["#51CF66", "#6C63FF"]),
]

selected_type = st.session_state.get("sel_type", "Technical")

for col, (icon, label, desc, grad) in zip(type_cols, types):
    is_sel = (selected_type == label)
    border = "#6C63FF" if is_sel else "rgba(255,255,255,0.1)"
    bg     = "rgba(108,99,255,0.12)" if is_sel else "rgba(255,255,255,0.04)"
    col.markdown(f"""
    <div style="background:{bg};border:2px solid {border};border-radius:16px;
                padding:24px;text-align:center;margin-bottom:8px;">
        <div style="font-size:2.5rem;">{icon}</div>
        <h3 style="color:white;margin:8px 0 4px 0;font-size:1.1rem;">{label}</h3>
        <p style="color:rgba(255,255,255,0.5);font-size:0.82rem;line-height:1.4;">{desc}</p>
    </div>
    """, unsafe_allow_html=True)
    if col.button(f"{'✓ Selected' if is_sel else 'Select'} {label}", key=f"type_{label}",
                  use_container_width=True):
        st.session_state["sel_type"] = label
        st.rerun()

selected_type = st.session_state.get("sel_type", "Technical")
st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)

# ── Step 2 · Difficulty ────────────────────────────────────────────────────────
st.markdown("### Step 2 · Difficulty Level")
diff_cols = st.columns(3)
difficulties = [
    ("🌱", "Beginner",     "Fundamental concepts, simple questions."),
    ("⚡", "Intermediate", "Standard industry-level questions."),
    ("🔥", "Advanced",     "Complex, deep-dive, FAANG-level questions."),
]
selected_diff = st.session_state.get("sel_diff", "Intermediate")

for col, (icon, label, desc) in zip(diff_cols, difficulties):
    is_sel = (selected_diff == label)
    border = "#4ECDC4" if is_sel else "rgba(255,255,255,0.1)"
    bg     = "rgba(78,205,196,0.1)" if is_sel else "rgba(255,255,255,0.04)"
    col.markdown(f"""
    <div style="background:{bg};border:2px solid {border};border-radius:14px;
                padding:18px;text-align:center;margin-bottom:8px;">
        <div style="font-size:2rem;">{icon}</div>
        <h4 style="color:white;margin:6px 0 2px 0;">{label}</h4>
        <p style="color:rgba(255,255,255,0.5);font-size:0.8rem;">{desc}</p>
    </div>
    """, unsafe_allow_html=True)
    if col.button(f"{'✓ ' if is_sel else ''}{label}", key=f"diff_{label}",
                  use_container_width=True):
        st.session_state["sel_diff"] = label
        st.rerun()

selected_diff = st.session_state.get("sel_diff", "Intermediate")
st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)

# ── Step 3 · Questions & timer ─────────────────────────────────────────────────
st.markdown("### Step 3 · Configure Session")
cfg1, cfg2, cfg3 = st.columns(3)

num_q = cfg1.select_slider(
    "Number of Questions",
    options=[5, 10, 15],
    value=st.session_state.get("sel_num_q", 10),
)
st.session_state["sel_num_q"] = num_q

timer = cfg2.select_slider(
    "Time Limit (minutes)",
    options=[10, 20, 30],
    value=st.session_state.get("sel_timer", 20),
)
st.session_state["sel_timer"] = timer

cfg3.markdown(f"""
<div style="background:rgba(108,99,255,0.1);border:1px solid rgba(108,99,255,0.3);
            border-radius:12px;padding:16px;text-align:center;margin-top:4px;">
    <div style="color:rgba(255,255,255,0.5);font-size:0.8rem;">Session Summary</div>
    <div style="color:white;font-size:1rem;margin-top:6px;font-weight:600;">
        {selected_type} · {selected_diff}
    </div>
    <div style="color:#4ECDC4;font-size:0.9rem;margin-top:4px;">
        {num_q} questions · {timer} min
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<div style='margin-top:24px;'></div>", unsafe_allow_html=True)

# ── Start button ───────────────────────────────────────────────────────────────
col_l, col_btn, col_r = st.columns([1, 2, 1])
with col_btn:
    if st.button("🚀 Start Interview", use_container_width=True):
        with st.spinner("Generating questions with AI…"):
            try:
                import json

                # Create interview record
                interview_id = db.create_interview(
                    user_id=user["id"],
                    interview_type=selected_type,
                    difficulty=selected_diff,
                    num_questions=num_q,
                    time_limit=timer,
                )

                # Generate questions
                from interview import generate_questions
                skills_raw = user.get("skills", "[]")
                try:
                    skill_list = json.loads(skills_raw) if isinstance(skills_raw, str) else skills_raw
                    skills_str = ", ".join(skill_list) if skill_list else "Python, Algorithms"
                except Exception:
                    skills_str = "Python, Algorithms"

                questions = generate_questions(
                    interview_id=interview_id,
                    interview_type=selected_type,
                    difficulty=selected_diff,
                    num_questions=num_q,
                    target_role=user.get("target_role", "Software Engineer"),
                    experience=user.get("experience", "2 years"),
                    skills=skills_str,
                )

                # Store in session
                st.session_state["current_interview_id"] = interview_id
                st.session_state["current_questions"]    = questions
                st.session_state["current_q_index"]      = 0
                st.session_state["answers"]              = {}
                st.session_state["evaluations"]          = {}
                st.session_state["interview_started"]    = True
                st.session_state["time_limit_sec"]       = timer * 60
                st.session_state["interview_type"]       = selected_type
                st.session_state["interview_difficulty"] = selected_diff

                st.success(f"✅ {len(questions)} questions generated! Redirecting to interview…")
                st.switch_page("pages/4_Interview.py")

            except Exception as e:
                st.error(f"Error starting interview: {e}")
                import traceback; st.code(traceback.format_exc())
