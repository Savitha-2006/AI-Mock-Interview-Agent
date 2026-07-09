"""
AI Mock Interview Agent — Main Entry Point
Login · Register · Splash Screen · Sidebar Navigation
"""

import streamlit as st
import time
import database as db
from utils import apply_custom_css, show_splash

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Mock Interview Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help":    "https://github.com/yourusername/ai-mock-interview",
        "Report a bug":"https://github.com/yourusername/ai-mock-interview/issues",
        "About":       "AI Mock Interview Agent — Powered by Grok & LangChain",
    },
)

# ── Init DB ────────────────────────────────────────────────────────────────────
db.init_db()
apply_custom_css()

# ── Splash screen (first load only) ───────────────────────────────────────────
if "splash_shown" not in st.session_state:
    st.session_state["splash_shown"] = True
    show_splash(2.0)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:20px 0 12px 0;">
        <div style="font-size:3rem;">🤖</div>
        <div style="font-size:1.1rem;font-weight:800;color:white;margin-top:4px;">
            AI Mock Interview
        </div>
        <div style="color:rgba(255,255,255,0.4);font-size:0.75rem;margin-top:2px;">
            Powered by Grok & LangChain
        </div>
    </div>
    <hr style="border:none;height:1px;
               background:linear-gradient(90deg,transparent,#6C63FF,transparent);
               margin:0 0 16px 0;">
    """, unsafe_allow_html=True)

    if "user" in st.session_state:
        user = st.session_state["user"]
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;padding:10px 12px;
                    background:rgba(108,99,255,0.1);border-radius:10px;margin-bottom:16px;
                    border:1px solid rgba(108,99,255,0.2);">
            <div style="font-size:1.8rem;">{user.get('avatar') or '🧑‍💻'}</div>
            <div>
                <div style="color:white;font-weight:600;font-size:0.88rem;">{user['name']}</div>
                <div style="color:rgba(255,255,255,0.45);font-size:0.72rem;">{user['email']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        nav_items = [
            ("📊", "Dashboard",           "pages/1_Dashboard.py"),
            ("👤", "Profile",             "pages/2_Profile.py"),
            ("🎯", "Start Interview",      "pages/3_Interview_Selection.py"),
            ("🎤", "Interview Room",       "pages/4_Interview.py"),
            ("📝", "Evaluation",          "pages/5_Evaluation.py"),
            ("📋", "Final Report",        "pages/6_Report.py"),
            ("💬", "AI Chat Coach",       "pages/7_AI_Chat.py"),
            ("🏢", "Company Questions",   "pages/8_Company_Questions.py"),
            ("📜", "History",             "pages/9_History.py"),
            ("🏆", "Leaderboard",         "pages/10_Leaderboard.py"),
        ]
        for icon, label, page in nav_items:
            if st.button(f"{icon}  {label}", key=f"nav_{label}", use_container_width=True):
                st.switch_page(page)

        st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)
        st.markdown('<hr style="border:none;border-top:1px solid rgba(255,255,255,0.08);">', unsafe_allow_html=True)
        if st.button("🚪 Logout", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    else:
        st.markdown("""
        <div class="toast-info" style="font-size:0.82rem;">
            👋 Please log in or register to access all features.
        </div>""", unsafe_allow_html=True)

# ── Main content: Login / Register ────────────────────────────────────────────
if "user" in st.session_state:
    # Already logged in — show welcome dashboard
    user = st.session_state["user"]
    stats = db.get_user_stats(user["id"])

    st.markdown(f"""
    <div style="text-align:center;padding:60px 20px 40px 20px;">
        <div style="font-size:4rem;margin-bottom:12px;">{user.get('avatar') or '🧑‍💻'}</div>
        <h1 class="animated-title">Welcome back, {user['name'].split()[0]}!</h1>
        <p style="color:rgba(255,255,255,0.55);font-size:1rem;margin-top:8px;">
            Ready for your next interview challenge?
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Quick stats
    c1, c2, c3, c4 = st.columns(4)
    quick = [
        (c1, "🎯", stats["total_interviews"],            "Total Interviews"),
        (c2, "⭐", f"{stats['overall_score']:.1f}/10",  "Overall Score"),
        (c3, "💻", f"{stats['technical_score']:.1f}/10","Technical Score"),
        (c4, "📅", stats["today_interviews"],            "Today"),
    ]
    for col, icon, val, label in quick:
        col.markdown(f"""
        <div class="metric-card">
            <div style="font-size:1.6rem;">{icon}</div>
            <div class="metric-value">{val}</div>
            <div class="metric-label">{label}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='margin-top:32px;'></div>", unsafe_allow_html=True)

    # Quick action buttons
    st.markdown("### 🚀 Quick Actions")
    qa1, qa2, qa3, qa4 = st.columns(4)
    actions = [
        (qa1, "🎯 Start Interview",    "pages/3_Interview_Selection.py"),
        (qa2, "📊 View Dashboard",     "pages/1_Dashboard.py"),
        (qa3, "💬 AI Chat Coach",      "pages/7_AI_Chat.py"),
        (qa4, "🏢 Company Questions",  "pages/8_Company_Questions.py"),
    ]
    for col, label, page in actions:
        if col.button(label, use_container_width=True):
            st.switch_page(page)

else:
    # ── Login / Register form ──────────────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center;padding:40px 0 20px 0;">
        <div style="font-size:4rem;margin-bottom:8px;">🤖</div>
        <h1 class="animated-title">AI Mock Interview Agent</h1>
        <p style="color:rgba(255,255,255,0.5);font-size:1rem;margin-top:6px;">
            Your AI-powered career coach · Practice · Improve · Get Hired
        </p>
    </div>
    """, unsafe_allow_html=True)

    _, center, _ = st.columns([1, 2, 1])
    with center:
        tab_login, tab_register = st.tabs(["🔐 Login", "📝 Register"])

        # ── LOGIN ──────────────────────────────────────────────────────────────
        with tab_login:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            with st.form("login_form"):
                st.markdown("#### Welcome back 👋")
                email    = st.text_input("📧 Email", placeholder="you@example.com")
                password = st.text_input("🔑 Password", type="password",
                                         placeholder="Your password")
                st.markdown("<div style='margin-top:4px;'></div>", unsafe_allow_html=True)
                submitted = st.form_submit_button("🚀 Login", use_container_width=True)

            if submitted:
                if not email or not password:
                    st.error("Please fill in all fields.")
                else:
                    user = db.authenticate_user(email.strip(), password)
                    if user:
                        st.session_state["user"] = user
                        st.success(f"✅ Welcome back, {user['name']}!")
                        time.sleep(0.8)
                        st.rerun()
                    else:
                        st.error("❌ Invalid email or password.")

            st.markdown("""
            <div style="text-align:center;margin-top:12px;">
                <span style="color:rgba(255,255,255,0.4);font-size:0.8rem;">
                    Don't have an account? Switch to the Register tab.
                </span>
            </div>""", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # Demo login hint
            st.markdown("""
            <div class="toast-info" style="font-size:0.8rem;margin-top:8px;">
                🧪 <b>Demo:</b> Register a new account to get started instantly.
                No credit card required.
            </div>""", unsafe_allow_html=True)

        # ── REGISTER ──────────────────────────────────────────────────────────
        with tab_register:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            with st.form("register_form"):
                st.markdown("#### Create your account 🎉")
                reg_name  = st.text_input("👤 Full Name", placeholder="John Doe")
                reg_email = st.text_input("📧 Email",     placeholder="you@example.com")
                reg_pass  = st.text_input("🔑 Password",  type="password",
                                          placeholder="Min 6 characters")
                reg_pass2 = st.text_input("🔑 Confirm Password", type="password",
                                          placeholder="Repeat password")
                reg_role  = st.text_input("🎯 Target Role",
                                          placeholder="e.g. Software Engineer, Data Scientist")
                reg_submitted = st.form_submit_button("✨ Create Account", use_container_width=True)

            if reg_submitted:
                if not all([reg_name, reg_email, reg_pass, reg_pass2]):
                    st.error("Please fill in all fields.")
                elif len(reg_pass) < 6:
                    st.error("Password must be at least 6 characters.")
                elif reg_pass != reg_pass2:
                    st.error("Passwords do not match.")
                else:
                    success = db.create_user(reg_name.strip(), reg_email.strip(), reg_pass)
                    if success:
                        # Also save target role
                        new_user = db.authenticate_user(reg_email.strip(), reg_pass)
                        if new_user and reg_role:
                            db.update_user_profile(new_user["id"], target_role=reg_role)
                            new_user = db.get_user(new_user["id"])
                        st.session_state["user"] = new_user
                        st.success(f"✅ Account created! Welcome, {reg_name}!")
                        time.sleep(0.8)
                        st.rerun()
                    else:
                        st.error("❌ Email already registered. Please login instead.")
            st.markdown('</div>', unsafe_allow_html=True)

    # ── Feature showcase ────────────────────────────────────────────────────────
    st.markdown("<div style='margin-top:48px;'></div>", unsafe_allow_html=True)
    st.markdown("""
    <h2 style="text-align:center;color:white;margin-bottom:24px;">
        Why AI Mock Interview Agent?
    </h2>""", unsafe_allow_html=True)

    f1, f2, f3, f4 = st.columns(4)
    features = [
        (f1, "🤖", "AI-Powered",       "Grok AI generates real interview questions and evaluates answers intelligently."),
        (f2, "📊", "Detailed Reports",  "Get comprehensive PDF reports with scores, strengths, weaknesses & improvement plans."),
        (f3, "🏢", "Company-wise Prep", "Practice with questions tailored to Google, Amazon, Microsoft and more."),
        (f4, "📈", "Track Progress",    "Monitor your growth with interactive charts, heatmaps and leaderboards."),
    ]
    for col, icon, title, desc in features:
        col.markdown(f"""
        <div class="glass-card" style="text-align:center;padding:24px 16px;">
            <div style="font-size:2.5rem;margin-bottom:10px;">{icon}</div>
            <h4 style="color:white;margin:0 0 8px 0;">{title}</h4>
            <p style="color:rgba(255,255,255,0.5);font-size:0.82rem;line-height:1.5;margin:0;">
                {desc}
            </p>
        </div>""", unsafe_allow_html=True)
