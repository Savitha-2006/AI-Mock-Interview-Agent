"""
Interview history and previous reports page.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import pandas as pd
import json
import database as db
from utils import apply_custom_css, score_color, score_emoji

st.set_page_config(page_title="History · AI Interview", page_icon="📜", layout="wide")
apply_custom_css()

if "user" not in st.session_state:
    st.warning("Please log in first.")
    st.stop()

user    = st.session_state["user"]
user_id = user["id"]

st.markdown("""
<h1 style="font-size:1.9rem;font-weight:800;color:white;margin-bottom:4px;">
    📜 Interview History
</h1>
<p style="color:rgba(255,255,255,0.5);margin-bottom:20px;">
    All your past interviews, scores, and downloadable reports.
</p>
<hr style="border:none;height:1px;
           background:linear-gradient(90deg,transparent,#6C63FF,#4ECDC4,transparent);
           margin-bottom:28px;">
""", unsafe_allow_html=True)

interviews = db.get_user_interviews(user_id)
reports    = db.get_user_reports(user_id)

if not interviews:
    st.markdown("""
    <div class="toast-info" style="text-align:center;padding:40px;">
        <div style="font-size:3rem;margin-bottom:12px;">📭</div>
        <h3 style="color:white;">No interviews yet</h3>
        <p style="color:rgba(255,255,255,0.5);">Complete your first interview to see history here.</p>
    </div>""", unsafe_allow_html=True)
    if st.button("🎯 Start First Interview", use_container_width=False):
        st.switch_page("pages/3_Interview_Selection.py")
    st.stop()

# ── Search & filter ────────────────────────────────────────────────────────────
f1, f2, f3 = st.columns([2, 1, 1])
search    = f1.text_input("🔍 Search interviews", placeholder="Search by type, difficulty…")
filter_type = f2.selectbox("Type", ["All", "Technical", "HR", "Mixed"])
filter_status = f3.selectbox("Status", ["All", "completed", "pending"])

# Apply filters
filtered = interviews
if search:
    q = search.lower()
    filtered = [i for i in filtered
                if q in i.get("interview_type","").lower()
                or q in i.get("difficulty","").lower()]
if filter_type != "All":
    filtered = [i for i in filtered if i.get("interview_type") == filter_type]
if filter_status != "All":
    filtered = [i for i in filtered if i.get("status") == filter_status]

st.markdown(f"""
<div style="color:rgba(255,255,255,0.5);font-size:0.85rem;margin-bottom:16px;">
    Showing {len(filtered)} of {len(interviews)} interviews
</div>""", unsafe_allow_html=True)

# ── Interview cards ────────────────────────────────────────────────────────────
for iv in filtered:
    score     = iv.get("total_score", 0)
    color     = score_color(score)
    emoji     = score_emoji(score)
    status    = iv.get("status", "pending")
    s_icon    = "✅" if status == "completed" else "⏳"
    type_icon = {"Technical": "💻", "HR": "🤝", "Mixed": "🔀"}.get(
        iv.get("interview_type",""), "🎯")

    with st.expander(
        f"{type_icon} {iv.get('interview_type','')} · {iv.get('difficulty','')} · "
        f"{s_icon} {status.title()} · Score: {score:.1f}/10 · {iv.get('started_at','')[:10]}"
    ):
        col_info, col_scores, col_actions = st.columns([2, 2, 1])

        with col_info:
            st.markdown(f"""
            <div style="color:rgba(255,255,255,0.7);font-size:0.88rem;line-height:1.9;">
                <div>📅 <b>Date:</b> {iv.get('started_at','—')[:16]}</div>
                <div>🎯 <b>Type:</b> {iv.get('interview_type','—')}</div>
                <div>⚡ <b>Difficulty:</b> {iv.get('difficulty','—')}</div>
                <div>❓ <b>Questions:</b> {iv.get('num_questions','—')}</div>
                <div>⏱ <b>Time Limit:</b> {iv.get('time_limit','—')} min</div>
                <div>📌 <b>Status:</b> {s_icon} {status.title()}</div>
            </div>""", unsafe_allow_html=True)

        with col_scores:
            # Load scores from DB
            iv_scores = db.get_interview_scores(iv["id"])
            if iv_scores:
                def avg_s(key):
                    vals = [s.get(key, 0) for s in iv_scores]
                    return round(sum(vals) / len(vals), 1) if vals else 0

                score_items = [
                    ("Overall",       avg_s("overall_score"),       "#6C63FF"),
                    ("Technical",     avg_s("technical_score"),      "#4ECDC4"),
                    ("Communication", avg_s("communication_score"),  "#FF6B6B"),
                    ("Confidence",    avg_s("confidence_score"),     "#FFD43B"),
                ]
                for label, val, c in score_items:
                    pct = int(val * 10)
                    st.markdown(f"""
                    <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
                        <span style="color:rgba(255,255,255,0.5);font-size:0.78rem;width:100px;">
                            {label}
                        </span>
                        <div style="flex:1;background:rgba(255,255,255,0.08);
                                    border-radius:4px;height:6px;">
                            <div style="width:{pct}%;background:{c};
                                        height:6px;border-radius:4px;"></div>
                        </div>
                        <span style="color:{c};font-size:0.78rem;font-weight:700;">{val}</span>
                    </div>""", unsafe_allow_html=True)
            else:
                st.markdown(
                    '<p style="color:rgba(255,255,255,0.4);font-size:0.85rem;">No scores available</p>',
                    unsafe_allow_html=True
                )

        with col_actions:
            # View report
            iv_report = db.get_report_by_interview(iv["id"])
            if iv_report:
                if st.button("📋 View Report", key=f"rpt_{iv['id']}", use_container_width=True):
                    st.session_state["final_report"]          = iv_report
                    st.session_state["current_interview_id"]  = iv["id"]
                    st.switch_page("pages/6_Report.py")

                # Download PDF
                pdf_path = iv_report.get("pdf_path", "")
                if pdf_path and os.path.exists(pdf_path):
                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            "⬇ PDF", data=f.read(),
                            file_name=os.path.basename(pdf_path),
                            mime="application/pdf",
                            key=f"pdf_{iv['id']}",
                            use_container_width=True,
                        )
                else:
                    if st.button("📄 Gen PDF", key=f"gpdf_{iv['id']}", use_container_width=True):
                        with st.spinner("Generating…"):
                            try:
                                from report import generate_pdf_report
                                iv_scores_full = db.get_interview_scores(iv["id"])
                                full_user      = db.get_user(user_id)
                                pdf_p = generate_pdf_report(
                                    user=full_user,
                                    interview=iv,
                                    report=iv_report,
                                    scores=iv_scores_full,
                                )
                                with open(pdf_p, "rb") as f:
                                    st.download_button(
                                        "⬇ Download PDF",
                                        data=f.read(),
                                        file_name=os.path.basename(pdf_p),
                                        mime="application/pdf",
                                        key=f"dl_{iv['id']}",
                                        use_container_width=True,
                                    )
                            except Exception as e:
                                st.error(f"PDF error: {e}")

# ── CSV export of all history ──────────────────────────────────────────────────
st.markdown("---")
st.markdown("### 📥 Export All History")
if interviews:
    export_data = [{
        "Date":       iv.get("started_at","")[:10],
        "Type":       iv.get("interview_type",""),
        "Difficulty": iv.get("difficulty",""),
        "Questions":  iv.get("num_questions",""),
        "Time Limit": iv.get("time_limit",""),
        "Status":     iv.get("status",""),
        "Score":      iv.get("total_score", 0),
    } for iv in interviews]
    df_export = pd.DataFrame(export_data)
    st.download_button(
        "📊 Download Full History CSV",
        data=df_export.to_csv(index=False),
        file_name=f"interview_history_{user_id}.csv",
        mime="text/csv",
    )
