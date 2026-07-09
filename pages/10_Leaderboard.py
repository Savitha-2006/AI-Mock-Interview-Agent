"""
Leaderboard page — top performers and achievements wall.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import database as db
from utils import apply_custom_css, get_level

st.set_page_config(page_title="Leaderboard · AI Interview", page_icon="🏆", layout="wide")
apply_custom_css()

if "user" not in st.session_state:
    st.warning("Please log in first.")
    st.stop()

user    = st.session_state["user"]
user_id = user["id"]

st.markdown("""
<h1 style="font-size:1.9rem;font-weight:800;color:white;margin-bottom:4px;">
    🏆 Leaderboard & Achievements
</h1>
<p style="color:rgba(255,255,255,0.5);margin-bottom:20px;">
    Top performers and your achievement wall.
</p>
<hr style="border:none;height:1px;
           background:linear-gradient(90deg,transparent,#6C63FF,#4ECDC4,transparent);
           margin-bottom:28px;">
""", unsafe_allow_html=True)

# ── Build leaderboard from DB ──────────────────────────────────────────────────
conn = db.get_connection()
rows = conn.execute("""
    SELECT u.id, u.name, u.avatar,
           COUNT(i.id)           AS total_interviews,
           AVG(s.overall_score)  AS avg_score,
           MAX(s.overall_score)  AS best_score
    FROM users u
    LEFT JOIN interviews i ON i.user_id = u.id AND i.status = 'completed'
    LEFT JOIN scores s     ON s.user_id = u.id
    GROUP BY u.id
    HAVING total_interviews > 0
    ORDER BY avg_score DESC
    LIMIT 20
""").fetchall()
conn.close()

leaderboard = [dict(r) for r in rows]

tab_lb, tab_ach = st.tabs(["🏆 Leaderboard", "🎖️ My Achievements"])

# ── Leaderboard tab ────────────────────────────────────────────────────────────
with tab_lb:
    if not leaderboard:
        st.markdown("""
        <div class="toast-info" style="text-align:center;padding:40px;">
            <div style="font-size:3rem;margin-bottom:12px;">🏆</div>
            <h3 style="color:white;">Leaderboard is empty</h3>
            <p style="color:rgba(255,255,255,0.5);">
                Complete interviews to appear on the leaderboard!
            </p>
        </div>""", unsafe_allow_html=True)
    else:
        # Top 3 podium
        if len(leaderboard) >= 3:
            st.markdown("### 🥇 Top 3 Performers")
            p2, p1, p3 = st.columns([1, 1.2, 1])
            podium = [
                (p1, leaderboard[0], "🥇", "#FFD700", "1st"),
                (p2, leaderboard[1], "🥈", "#C0C0C0", "2nd"),
                (p3, leaderboard[2] if len(leaderboard) > 2 else leaderboard[1], "🥉", "#CD7F32", "3rd"),
            ]
            for col, entry, medal, color, pos in podium:
                avg  = entry.get("avg_score") or 0
                lvl, lvl_emoji = get_level(avg)
                col.markdown(f"""
                <div class="glass-card" style="text-align:center;border-color:{color}44;
                             padding:24px 16px;">
                    <div style="font-size:2.5rem;">{medal}</div>
                    <div style="font-size:2rem;margin:8px 0;">
                        {entry.get('avatar') or '🧑‍💻'}
                    </div>
                    <div style="color:white;font-weight:700;font-size:1rem;">
                        {entry['name'][:16]}
                    </div>
                    <div style="color:{color};font-size:1.4rem;font-weight:800;margin:6px 0;">
                        {avg:.1f}/10
                    </div>
                    <div style="color:rgba(255,255,255,0.5);font-size:0.78rem;">
                        {lvl_emoji} {lvl} · {entry.get('total_interviews',0)} interviews
                    </div>
                </div>""", unsafe_allow_html=True)

        st.markdown("### 📋 Full Rankings")
        rank_colors = {1: "#FFD700", 2: "#C0C0C0", 3: "#CD7F32"}
        for rank, entry in enumerate(leaderboard, 1):
            avg     = entry.get("avg_score") or 0
            best    = entry.get("best_score") or 0
            total   = entry.get("total_interviews") or 0
            lvl, le = get_level(avg)
            is_me   = (entry["id"] == user_id)
            bg      = "rgba(108,99,255,0.15)" if is_me else "rgba(255,255,255,0.04)"
            border  = "#6C63FF" if is_me else "rgba(255,255,255,0.08)"
            r_color = rank_colors.get(rank, "rgba(255,255,255,0.5)")

            st.markdown(f"""
            <div style="background:{bg};border:1px solid {border};border-radius:12px;
                        padding:14px 20px;display:flex;align-items:center;
                        justify-content:space-between;margin-bottom:8px;">
                <div style="display:flex;align-items:center;gap:16px;">
                    <div style="font-size:1.3rem;font-weight:800;color:{r_color};
                                width:36px;text-align:center;">
                        #{rank}
                    </div>
                    <div style="font-size:1.5rem;">
                        {entry.get('avatar') or '🧑‍💻'}
                    </div>
                    <div>
                        <div style="color:white;font-weight:600;font-size:0.92rem;">
                            {entry['name']} {'<span style="color:#6C63FF;font-size:0.75rem;">(You)</span>' if is_me else ''}
                        </div>
                        <div style="color:rgba(255,255,255,0.45);font-size:0.78rem;">
                            {le} {lvl} · {total} interviews
                        </div>
                    </div>
                </div>
                <div style="text-align:right;">
                    <div style="color:#6C63FF;font-size:1.2rem;font-weight:800;">
                        {avg:.1f}/10
                    </div>
                    <div style="color:rgba(255,255,255,0.4);font-size:0.75rem;">
                        Best: {best:.1f}
                    </div>
                </div>
            </div>""", unsafe_allow_html=True)

# ── Achievements tab ───────────────────────────────────────────────────────────
with tab_ach:
    achievements = db.get_user_achievements(user_id)
    stats        = db.get_user_stats(user_id)

    # User level card
    lvl, le = get_level(stats["overall_score"])
    st.markdown(f"""
    <div class="glass-card" style="text-align:center;padding:32px;
         background:linear-gradient(135deg,rgba(108,99,255,0.15),rgba(78,205,196,0.1));">
        <div style="font-size:3rem;">{le}</div>
        <h2 style="color:white;margin:8px 0;">{user['name']}</h2>
        <div style="color:#6C63FF;font-size:1.3rem;font-weight:700;">{lvl}</div>
        <div style="color:rgba(255,255,255,0.5);font-size:0.85rem;margin-top:4px;">
            {stats['total_interviews']} interviews · {stats['overall_score']:.1f}/10 avg
        </div>
    </div>""", unsafe_allow_html=True)

    st.markdown("### 🎖️ Earned Achievements")
    if achievements:
        ach_cols = st.columns(2)
        for i, ach in enumerate(achievements):
            ach_cols[i % 2].markdown(f"""
            <div class="achievement" style="margin-bottom:10px;">
                <span style="font-size:2rem;">{ach['icon']}</span>
                <div>
                    <div style="color:white;font-weight:700;font-size:0.95rem;">
                        {ach['title']}
                    </div>
                    <div style="color:rgba(255,255,255,0.5);font-size:0.78rem;">
                        {ach['description']}
                    </div>
                    <div style="color:rgba(255,255,255,0.3);font-size:0.72rem;margin-top:2px;">
                        Earned: {ach.get('earned_at','')[:10]}
                    </div>
                </div>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="toast-info" style="text-align:center;padding:24px;">
            🎯 Complete interviews to earn achievements!
        </div>""", unsafe_allow_html=True)

    # All possible achievements
    st.markdown("### 🔒 All Achievements")
    all_achievements = [
        ("🎯", "First Interview",    "Complete your first mock interview"),
        ("⚔️", "Interview Warrior",  "Complete 5 mock interviews"),
        ("🏆", "Interview Master",   "Complete 10 mock interviews"),
        ("🌟", "Perfect Score",      "Score 9+ in an interview"),
        ("🚀", "High Performer",     "Score 7+ in an interview"),
        ("📚", "Knowledge Seeker",   "Use the AI chat 10 times"),
        ("💼", "Career Ready",       "Complete all interview types"),
        ("⚡", "Speed Demon",        "Complete interview under 10 minutes"),
    ]
    earned_titles = {a["title"] for a in achievements}
    all_cols = st.columns(2)
    for i, (icon, title, desc) in enumerate(all_achievements):
        earned = title in earned_titles
        all_cols[i % 2].markdown(f"""
        <div style="background:{'rgba(108,99,255,0.1)' if earned else 'rgba(255,255,255,0.03)'};
                    border:1px solid {'rgba(108,99,255,0.4)' if earned else 'rgba(255,255,255,0.08)'};
                    border-radius:10px;padding:12px;display:flex;gap:12px;
                    align-items:center;margin-bottom:8px;
                    opacity:{'1' if earned else '0.5'};">
            <span style="font-size:1.6rem;{'filter:none' if earned else 'filter:grayscale(100%)'}">
                {icon}
            </span>
            <div>
                <div style="color:{'white' if earned else 'rgba(255,255,255,0.5)'};
                            font-weight:600;font-size:0.88rem;">
                    {title} {'✓' if earned else '🔒'}
                </div>
                <div style="color:rgba(255,255,255,0.4);font-size:0.76rem;">{desc}</div>
            </div>
        </div>""", unsafe_allow_html=True)
