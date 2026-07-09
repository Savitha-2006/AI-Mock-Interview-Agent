"""
Candidate profile page — edit name, skills, target role, upload resume.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import json
import PyPDF2
import io

import database as db
from utils import apply_custom_css

st.set_page_config(page_title="Profile · AI Interview", page_icon="👤", layout="wide")
apply_custom_css()

if "user" not in st.session_state:
    st.warning("Please log in first.")
    st.stop()

user    = st.session_state["user"]
user_id = user["id"]

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<h1 style="font-size:1.9rem;font-weight:800;color:white;margin-bottom:4px;">
    👤 Candidate Profile
</h1>
<p style="color:rgba(255,255,255,0.5);margin-bottom:24px;">
    Keep your profile updated for personalised interview questions.
</p>
<hr style="border:none;height:1px;
           background:linear-gradient(90deg,transparent,#6C63FF,#4ECDC4,transparent);
           margin-bottom:24px;">
""", unsafe_allow_html=True)

col_avatar, col_form = st.columns([1, 3])

# ── Avatar / summary panel ─────────────────────────────────────────────────────
with col_avatar:
    st.markdown(f"""
    <div class="glass-card" style="text-align:center;padding:32px 16px;">
        <div style="font-size:4rem;margin-bottom:12px;">
            {user.get('avatar') or '🧑‍💻'}
        </div>
        <h3 style="color:white;margin:0;font-size:1.2rem;">{user['name']}</h3>
        <p style="color:rgba(255,255,255,0.5);font-size:0.85rem;margin:4px 0;">
            {user['email']}
        </p>
        <div style="margin-top:12px;">
            <span style="background:rgba(108,99,255,0.2);color:#a8a4ff;
                         padding:4px 12px;border-radius:20px;font-size:0.8rem;
                         border:1px solid rgba(108,99,255,0.3);">
                {user.get('target_role') or 'Role not set'}
            </span>
        </div>
        <div style="margin-top:12px;color:rgba(255,255,255,0.45);font-size:0.8rem;">
            🗓️ Member since {user.get('created_at','')[:10]}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Avatar picker
    st.markdown("**Choose Avatar**")
    avatars = ["🧑‍💻", "👨‍💼", "👩‍💼", "🧑‍🎓", "👨‍🔬", "👩‍🔬", "🦸", "🧙"]
    avatar_cols = st.columns(4)
    for i, av in enumerate(avatars):
        if avatar_cols[i % 4].button(av, key=f"av_{i}"):
            db.update_user_profile(user_id, avatar=av)
            st.session_state["user"]["avatar"] = av
            st.rerun()

# ── Edit form ──────────────────────────────────────────────────────────────────
with col_form:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("#### ✏️ Edit Profile")

    with st.form("profile_form"):
        r1c1, r1c2 = st.columns(2)
        name        = r1c1.text_input("Full Name",    value=user.get("name", ""))
        email       = r1c2.text_input("Email",        value=user.get("email", ""), disabled=True)

        r2c1, r2c2 = st.columns(2)
        target_role = r2c1.text_input("Target Role",  value=user.get("target_role", ""))
        experience  = r2c2.selectbox(
            "Experience Level",
            ["0-1 years", "1-2 years", "2-4 years", "4-6 years", "6+ years"],
            index=["0-1 years","1-2 years","2-4 years","4-6 years","6+ years"].index(
                user.get("experience", "0-1 years")
            ) if user.get("experience") in ["0-1 years","1-2 years","2-4 years","4-6 years","6+ years"] else 0
        )

        # Skills multi-select
        all_skills = [
            "Python", "JavaScript", "Java", "C++", "C#", "Go", "Rust",
            "Data Structures", "Algorithms", "System Design", "SQL",
            "NoSQL", "React", "Node.js", "Django", "FastAPI", "Docker",
            "Kubernetes", "AWS", "GCP", "Azure", "Machine Learning",
            "Deep Learning", "NLP", "Computer Vision", "DevOps", "CI/CD",
            "Agile", "Communication", "Leadership", "Problem Solving",
        ]
        current_skills = []
        try:
            raw = user.get("skills", "[]")
            current_skills = json.loads(raw) if isinstance(raw, str) else raw
        except Exception:
            current_skills = []

        selected_skills = st.multiselect(
            "Skills", all_skills, default=current_skills
        )

        preferred_type = st.selectbox(
            "Preferred Interview Type",
            ["Technical", "HR", "Mixed"],
        )

        submitted = st.form_submit_button("💾 Save Profile", use_container_width=True)

    if submitted:
        db.update_user_profile(
            user_id,
            name=name,
            target_role=target_role,
            experience=experience,
            skills=json.dumps(selected_skills),
        )
        refreshed = db.get_user(user_id)
        st.session_state["user"] = refreshed
        st.success("✅ Profile updated successfully!")
        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Resume upload ──────────────────────────────────────────────────────────
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("#### 📄 Resume Upload & Analysis")

    uploaded = st.file_uploader(
        "Upload your resume (PDF)", type=["pdf"],
        help="Your resume will be analysed to personalise interview questions."
    )

    if uploaded:
        col_a, col_b = st.columns([2, 1])
        with col_a:
            st.markdown(f"""
            <div class="toast-success">
                📎 <b>{uploaded.name}</b> uploaded ({uploaded.size // 1024} KB)
            </div>""", unsafe_allow_html=True)

        with col_b:
            if st.button("🔍 Analyse Resume"):
                with st.spinner("Analysing resume with AI…"):
                    try:
                        reader = PyPDF2.PdfReader(io.BytesIO(uploaded.read()))
                        text   = " ".join(p.extract_text() or "" for p in reader.pages)

                        from evaluation import analyse_resume
                        result = analyse_resume(text, target_role or "Software Engineer")
                        st.session_state["resume_analysis"] = result
                    except Exception as e:
                        st.error(f"Could not parse PDF: {e}")

    if "resume_analysis" in st.session_state:
        r = st.session_state["resume_analysis"]
        st.markdown("---")
        st.markdown("##### 📊 Resume Analysis Results")

        sc1, sc2 = st.columns(2)
        sc1.metric("Overall Resume Score", f"{r.get('overall_score',0)}/100")
        sc2.metric("ATS Compatibility",    f"{r.get('ats_score',0)}/100")

        t1, t2, t3 = st.tabs(["✅ Strengths", "⚠️ Improvements", "🔑 Keywords"])
        with t1:
            for s in r.get("strengths", []):
                st.markdown(f"• {s}")
        with t2:
            for imp in r.get("improvements", []):
                st.markdown(f"• {imp}")
        with t3:
            kws = r.get("keywords_to_add", [])
            if kws:
                st.markdown(" ".join(
                    f'<span style="background:rgba(108,99,255,0.2);color:#a8a4ff;'
                    f'padding:3px 10px;border-radius:12px;font-size:0.8rem;'
                    f'border:1px solid rgba(108,99,255,0.3);margin:3px;display:inline-block;">'
                    f'{k}</span>'
                    for k in kws
                ), unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
