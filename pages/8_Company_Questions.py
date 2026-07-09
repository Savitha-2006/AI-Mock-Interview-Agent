"""
Company-wise interview questions page.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
from utils import apply_custom_css

st.set_page_config(page_title="Company Questions · AI Interview", page_icon="🏢", layout="wide")
apply_custom_css()

if "user" not in st.session_state:
    st.warning("Please log in first.")
    st.stop()

user = st.session_state["user"]

st.markdown("""
<h1 style="font-size:1.9rem;font-weight:800;color:white;margin-bottom:4px;">
    🏢 Company-wise Interview Questions
</h1>
<p style="color:rgba(255,255,255,0.5);margin-bottom:20px;">
    Get interview questions tailored to specific companies and roles.
</p>
<hr style="border:none;height:1px;
           background:linear-gradient(90deg,transparent,#6C63FF,#4ECDC4,transparent);
           margin-bottom:28px;">
""", unsafe_allow_html=True)

# ── Company selector ───────────────────────────────────────────────────────────
companies = {
    "Google":    "🔵", "Amazon":    "🟠", "Microsoft": "🟦",
    "Meta":      "🔷", "Apple":     "⚪", "Netflix":   "🔴",
    "Tesla":     "⚡", "Uber":      "⬛", "Airbnb":    "🩷",
    "LinkedIn":  "🔗", "Twitter/X": "❌", "Spotify":   "🟢",
    "Infosys":   "🔵", "TCS":       "🔵", "Wipro":     "🟣",
    "Flipkart":  "💛", "Swiggy":    "🟠", "Zomato":    "❤️",
    "Startup":   "🚀", "Other":     "🏢",
}

st.markdown("### Select Company")
company_cols = st.columns(5)
selected_company = st.session_state.get("sel_company", "Google")

for i, (company, emoji) in enumerate(companies.items()):
    col = company_cols[i % 5]
    is_sel = (selected_company == company)
    border = "#6C63FF" if is_sel else "rgba(255,255,255,0.1)"
    bg     = "rgba(108,99,255,0.15)" if is_sel else "rgba(255,255,255,0.04)"
    col.markdown(f"""
    <div style="background:{bg};border:2px solid {border};border-radius:12px;
                padding:10px;text-align:center;margin-bottom:6px;">
        <div style="font-size:1.5rem;">{emoji}</div>
        <div style="color:white;font-size:0.78rem;font-weight:{'700' if is_sel else '400'};">
            {company}
        </div>
    </div>""", unsafe_allow_html=True)
    if col.button("Select" if not is_sel else "✓", key=f"co_{company}",
                  use_container_width=True):
        st.session_state["sel_company"] = company
        st.rerun()

selected_company = st.session_state.get("sel_company", "Google")
st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)

# ── Configuration ──────────────────────────────────────────────────────────────
st.markdown("### Configure")
cfg1, cfg2, cfg3 = st.columns(3)

role = cfg1.text_input(
    "Target Role",
    value=user.get("target_role", "Software Engineer"),
    placeholder="e.g. Software Engineer, Data Scientist…"
)
difficulty = cfg2.selectbox("Difficulty", ["Beginner", "Intermediate", "Advanced"], index=1)
num_q      = cfg3.select_slider("Number of Questions", options=[5, 10, 15, 20], value=10)

st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)
col_l, col_btn, col_r = st.columns([1, 2, 1])
with col_btn:
    generate = st.button(
        f"🔍 Generate {companies[selected_company]} {selected_company} Questions",
        use_container_width=True, type="primary"
    )

# ── Results ────────────────────────────────────────────────────────────────────
if generate:
    with st.spinner(f"Generating {selected_company} questions with AI…"):
        try:
            from interview import generate_company_questions
            questions = generate_company_questions(
                company_name=selected_company,
                role=role,
                difficulty=difficulty,
                num_questions=num_q,
            )
            st.session_state["company_questions"] = questions
            st.session_state["company_name"]      = selected_company
        except Exception as e:
            st.error(f"Error: {e}")

if "company_questions" in st.session_state:
    qs      = st.session_state["company_questions"]
    company = st.session_state.get("company_name", selected_company)

    st.markdown(f"---")
    st.markdown(f"### {companies.get(company,'🏢')} {company} Interview Questions")
    st.markdown(f"""
    <div class="toast-success">
        ✅ Generated <b>{len(qs)}</b> questions for <b>{company}</b>
        · Role: <b>{role}</b> · Difficulty: <b>{difficulty}</b>
    </div>""", unsafe_allow_html=True)
    st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)

    category_colors = {
        "technical":    "#4ECDC4",
        "behavioral":   "#FFD43B",
        "system_design":"#6C63FF",
        "coding":       "#51CF66",
        "hr":           "#FF6B6B",
    }
    category_icons = {
        "technical":    "💻",
        "behavioral":   "🧠",
        "system_design":"🏗️",
        "coding":       "⌨️",
        "hr":           "🤝",
    }

    for i, q in enumerate(qs, 1):
        cat   = q.get("category", "technical").lower()
        color = category_colors.get(cat, "#888")
        icon  = category_icons.get(cat, "❓")
        tip   = q.get("tips", "")

        with st.expander(f"{icon} Q{i}: {q.get('question','')[:80]}…"):
            st.markdown(f"""
            <div style="margin-bottom:12px;">
                <span style="background:{color}22;color:{color};
                             padding:3px 10px;border-radius:12px;font-size:0.78rem;
                             border:1px solid {color}44;">
                    {cat.replace('_',' ').title()}
                </span>
                {'<span style="background:rgba(108,99,255,0.15);color:#a8a4ff;padding:3px 10px;border-radius:12px;font-size:0.78rem;border:1px solid rgba(108,99,255,0.3);margin-left:6px;">Company Specific</span>' if q.get('company_specific') else ''}
            </div>
            <p style="color:white;font-size:0.95rem;font-weight:600;line-height:1.6;">
                {q.get('question','')}
            </p>
            """, unsafe_allow_html=True)

            if tip:
                st.markdown(f"""
                <div class="toast-info" style="margin-top:8px;">
                    💡 <b>Tip:</b> {tip}
                </div>""", unsafe_allow_html=True)

            # Practice answer area
            ans = st.text_area(
                "Practice your answer",
                placeholder="Type your answer here to practice…",
                height=100,
                key=f"cq_ans_{i}",
            )

    # Download as CSV
    st.markdown("---")
    import pandas as pd
    df = pd.DataFrame([{
        "Question":   q.get("question",""),
        "Category":   q.get("category",""),
        "Difficulty": q.get("difficulty",""),
        "Tips":       q.get("tips",""),
    } for q in qs])
    st.download_button(
        "📥 Download Questions as CSV",
        data=df.to_csv(index=False),
        file_name=f"{company}_interview_questions.csv",
        mime="text/csv",
        use_container_width=False,
    )
