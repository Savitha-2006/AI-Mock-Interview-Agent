"""
Utility functions for AI Mock Interview Agent.
"""

import streamlit as st
import time
import json
import re
from datetime import datetime


def apply_custom_css():
    """Inject the full custom CSS for the glassmorphism dark/light theme."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ── Root variables ── */
    :root {
        --primary: #6C63FF;
        --primary-light: #8B85FF;
        --secondary: #FF6B6B;
        --accent: #4ECDC4;
        --success: #51CF66;
        --warning: #FFD43B;
        --danger: #FF6B6B;
        --bg-dark: #0F0F1A;
        --bg-card: rgba(255,255,255,0.05);
        --glass: rgba(255,255,255,0.08);
        --glass-border: rgba(255,255,255,0.15);
        --text-primary: #FFFFFF;
        --text-secondary: rgba(255,255,255,0.65);
        --shadow: 0 8px 32px rgba(0,0,0,0.37);
        --radius: 16px;
        --radius-sm: 10px;
    }

    /* ── Global reset ── */
    * { font-family: 'Inter', sans-serif !important; }

    .stApp {
        background: linear-gradient(135deg, #0F0F1A 0%, #1A1A2E 50%, #16213E 100%);
        min-height: 100vh;
    }

    /* ── Hide Streamlit defaults ── */
    #MainMenu, footer, header { visibility: hidden; }
    .stDeployButton { display: none; }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: rgba(15,15,26,0.95) !important;
        border-right: 1px solid rgba(108,99,255,0.3) !important;
        backdrop-filter: blur(20px);
    }
    [data-testid="stSidebar"] .stMarkdown { color: #fff; }

    /* ── Cards / Glass panels ── */
    .glass-card {
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 16px;
        padding: 24px;
        backdrop-filter: blur(20px);
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
        transition: all 0.3s ease;
        margin-bottom: 16px;
    }
    .glass-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 40px rgba(108,99,255,0.2);
        border-color: rgba(108,99,255,0.4);
    }

    /* ── Metric cards ── */
    .metric-card {
        background: linear-gradient(135deg, rgba(108,99,255,0.15), rgba(78,205,196,0.1));
        border: 1px solid rgba(108,99,255,0.3);
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        transform: scale(1.03);
        border-color: rgba(108,99,255,0.6);
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #6C63FF, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .metric-label {
        font-size: 0.8rem;
        color: rgba(255,255,255,0.6);
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 4px;
    }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #6C63FF, #4ECDC4) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        letter-spacing: 0.5px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(108,99,255,0.4) !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(108,99,255,0.6) !important;
    }

    /* ── Inputs ── */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        background: rgba(255,255,255,0.06) !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        border-radius: 10px !important;
        color: white !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #6C63FF !important;
        box-shadow: 0 0 0 2px rgba(108,99,255,0.2) !important;
    }

    /* ── Progress bars ── */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #6C63FF, #4ECDC4) !important;
        border-radius: 10px !important;
    }

    /* ── Score badge ── */
    .score-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 60px; height: 60px;
        border-radius: 50%;
        font-size: 1.1rem;
        font-weight: 800;
        border: 3px solid;
    }
    .score-high  { background: rgba(81,207,102,0.2);  border-color: #51CF66; color: #51CF66; }
    .score-mid   { background: rgba(255,212,59,0.2);   border-color: #FFD43B; color: #FFD43B; }
    .score-low   { background: rgba(255,107,107,0.2);  border-color: #FF6B6B; color: #FF6B6B; }

    /* ── Section header ── */
    .section-header {
        font-size: 1.6rem;
        font-weight: 800;
        background: linear-gradient(135deg, #6C63FF, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 8px;
    }

    /* ── Interview type cards ── */
    .interview-card {
        background: rgba(255,255,255,0.05);
        border: 2px solid rgba(108,99,255,0.2);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    .interview-card:hover {
        border-color: #6C63FF;
        background: rgba(108,99,255,0.1);
        transform: translateY(-4px);
    }
    .interview-card.selected {
        border-color: #6C63FF;
        background: rgba(108,99,255,0.15);
        box-shadow: 0 0 20px rgba(108,99,255,0.3);
    }

    /* ── Achievement badge ── */
    .achievement {
        background: linear-gradient(135deg, rgba(255,212,59,0.15), rgba(255,107,107,0.1));
        border: 1px solid rgba(255,212,59,0.3);
        border-radius: 12px;
        padding: 12px 16px;
        display: flex;
        align-items: center;
        gap: 12px;
    }

    /* ── Sidebar nav links ── */
    .nav-link {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 10px 14px;
        border-radius: 10px;
        color: rgba(255,255,255,0.7);
        text-decoration: none;
        transition: all 0.2s ease;
        margin: 2px 0;
        font-size: 0.9rem;
    }
    .nav-link:hover, .nav-link.active {
        background: rgba(108,99,255,0.2);
        color: white;
    }

    /* ── Animated gradient text ── */
    @keyframes gradient-shift {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    .animated-title {
        background: linear-gradient(270deg, #6C63FF, #4ECDC4, #FF6B6B, #FFD43B);
        background-size: 400% 400%;
        animation: gradient-shift 4s ease infinite;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 2.5rem;
        font-weight: 800;
    }

    /* ── Toast-like info boxes ── */
    .toast-success {
        background: rgba(81,207,102,0.15);
        border-left: 4px solid #51CF66;
        border-radius: 8px;
        padding: 12px 16px;
        color: #51CF66;
        margin: 8px 0;
    }
    .toast-warning {
        background: rgba(255,212,59,0.15);
        border-left: 4px solid #FFD43B;
        border-radius: 8px;
        padding: 12px 16px;
        color: #FFD43B;
        margin: 8px 0;
    }
    .toast-error {
        background: rgba(255,107,107,0.15);
        border-left: 4px solid #FF6B6B;
        border-radius: 8px;
        padding: 12px 16px;
        color: #FF6B6B;
        margin: 8px 0;
    }
    .toast-info {
        background: rgba(108,99,255,0.15);
        border-left: 4px solid #6C63FF;
        border-radius: 8px;
        padding: 12px 16px;
        color: #a8a4ff;
        margin: 8px 0;
    }

    /* ── Divider ── */
    .gradient-divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, #6C63FF, #4ECDC4, transparent);
        border: none;
        margin: 20px 0;
    }

    /* ── Question box ── */
    .question-box {
        background: linear-gradient(135deg, rgba(108,99,255,0.12), rgba(78,205,196,0.08));
        border: 1px solid rgba(108,99,255,0.3);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
    }

    /* ── Timer ── */
    .timer-display {
        font-size: 2rem;
        font-weight: 800;
        color: #4ECDC4;
        text-align: center;
        padding: 12px;
        background: rgba(78,205,196,0.1);
        border-radius: 12px;
        border: 1px solid rgba(78,205,196,0.3);
    }
    .timer-warning { color: #FFD43B; border-color: rgba(255,212,59,0.4); background: rgba(255,212,59,0.1); }
    .timer-danger  { color: #FF6B6B; border-color: rgba(255,107,107,0.4); background: rgba(255,107,107,0.1); }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: rgba(255,255,255,0.05); }
    ::-webkit-scrollbar-thumb {
        background: rgba(108,99,255,0.5);
        border-radius: 3px;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255,255,255,0.05);
        border-radius: 12px;
        padding: 4px;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        color: rgba(255,255,255,0.6);
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(108,99,255,0.3) !important;
        color: white !important;
    }

    /* ── Select/Radio ── */
    .stRadio > div { gap: 8px; }
    .stRadio label {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 8px !important;
        padding: 8px 14px !important;
        color: white !important;
        transition: all 0.2s !important;
    }
    </style>
    """, unsafe_allow_html=True)


def render_metric_card(icon: str, value, label: str, delta: str = ""):
    delta_html = f'<div style="font-size:0.75rem;color:#51CF66;margin-top:4px;">{delta}</div>' if delta else ""
    return f"""
    <div class="metric-card">
        <div style="font-size:1.8rem;margin-bottom:4px;">{icon}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-label">{label}</div>
        {delta_html}
    </div>
    """


def render_glass_card(content: str, extra_style: str = ""):
    return f'<div class="glass-card" style="{extra_style}">{content}</div>'


def score_color(score: float) -> str:
    if score >= 7:   return "#51CF66"
    if score >= 5:   return "#FFD43B"
    return "#FF6B6B"


def score_class(score: float) -> str:
    if score >= 7:   return "score-high"
    if score >= 5:   return "score-mid"
    return "score-low"


def score_emoji(score: float) -> str:
    if score >= 9:  return "🌟"
    if score >= 7:  return "✅"
    if score >= 5:  return "⚡"
    if score >= 3:  return "⚠️"
    return "❌"


def format_time(seconds: int) -> str:
    m, s = divmod(seconds, 60)
    return f"{m:02d}:{s:02d}"


def parse_json_response(text: str) -> dict | list:
    """Robustly parse JSON from LLM response (strips markdown fences)."""
    text = text.strip()
    # Remove markdown code fences
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Try to find first JSON object/array
        match = re.search(r'(\[.*\]|\{.*\})', text, re.DOTALL)
        if match:
            return json.loads(match.group(1))
        raise


def show_splash(duration: float = 2.0):
    """Display animated splash screen."""
    placeholder = st.empty()
    placeholder.markdown("""
    <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;
                height:80vh;text-align:center;">
        <div style="font-size:5rem;margin-bottom:16px;animation:pulse 1s ease infinite;">🤖</div>
        <h1 class="animated-title">AI Mock Interview Agent</h1>
        <p style="color:rgba(255,255,255,0.6);font-size:1.1rem;margin-top:8px;">
            Your AI-Powered Career Coach
        </p>
        <div style="margin-top:32px;width:300px;">
            <div style="background:rgba(255,255,255,0.1);border-radius:10px;overflow:hidden;height:4px;">
                <div style="background:linear-gradient(90deg,#6C63FF,#4ECDC4);
                            height:100%;width:100%;animation:loading 2s ease-in-out;
                            border-radius:10px;"></div>
            </div>
        </div>
        <p style="color:rgba(255,255,255,0.4);font-size:0.85rem;margin-top:16px;">
            Initialising AI models…
        </p>
    </div>
    <style>
    @keyframes pulse { 0%,100%{transform:scale(1)} 50%{transform:scale(1.1)} }
    @keyframes loading { 0%{width:0%} 100%{width:100%} }
    </style>
    """, unsafe_allow_html=True)
    time.sleep(duration)
    placeholder.empty()


def confetti_animation():
    """Trigger confetti via HTML/JS injection."""
    st.markdown("""
    <script>
    (function(){
        var colors=['#6C63FF','#4ECDC4','#FF6B6B','#FFD43B','#51CF66'];
        for(var i=0;i<80;i++){
            var div=document.createElement('div');
            div.style.cssText='position:fixed;top:-10px;border-radius:2px;opacity:0.9;z-index:9999;' +
                'width:'+(Math.random()*8+4)+'px;height:'+(Math.random()*8+4)+'px;' +
                'left:'+(Math.random()*100)+'vw;' +
                'background:'+colors[Math.floor(Math.random()*colors.length)]+';' +
                'animation:fall '+(Math.random()*2+1.5)+'s ease-in '+(Math.random()*2)+'s forwards;';
            document.body.appendChild(div);
            setTimeout(function(d){d.remove();},(Math.random()*2+3)*1000,div);
        }
        if(!document.getElementById('confetti-style')){
            var s=document.createElement('style');
            s.id='confetti-style';
            s.textContent='@keyframes fall{0%{transform:translateY(0) rotate(0)}100%{transform:translateY(110vh) rotate(720deg)}}';
            document.head.appendChild(s);
        }
    })();
    </script>
    """, unsafe_allow_html=True)


def render_progress_ring(value: float, max_val: float = 10, size: int = 120,
                          label: str = "", color: str = "#6C63FF") -> str:
    pct = min(value / max_val, 1.0)
    circumference = 2 * 3.14159 * 45
    offset = circumference * (1 - pct)
    text = f"{value:.1f}"
    return f"""
    <div style="text-align:center;display:inline-flex;flex-direction:column;align-items:center;">
        <svg width="{size}" height="{size}" viewBox="0 0 100 100">
            <circle cx="50" cy="50" r="45" fill="none"
                    stroke="rgba(255,255,255,0.1)" stroke-width="8"/>
            <circle cx="50" cy="50" r="45" fill="none"
                    stroke="{color}" stroke-width="8"
                    stroke-dasharray="{circumference:.1f}"
                    stroke-dashoffset="{offset:.1f}"
                    stroke-linecap="round"
                    transform="rotate(-90 50 50)"
                    style="transition:stroke-dashoffset 1s ease;"/>
            <text x="50" y="50" text-anchor="middle" dominant-baseline="central"
                  fill="white" font-size="18" font-weight="bold">{text}</text>
        </svg>
        <span style="color:rgba(255,255,255,0.6);font-size:0.75rem;margin-top:4px;">{label}</span>
    </div>
    """


def get_level(score: float) -> tuple[str, str]:
    """Return (level_name, emoji) based on overall score."""
    if score >= 9:  return "Expert",       "🌟"
    if score >= 7:  return "Advanced",     "🚀"
    if score >= 5:  return "Intermediate", "⚡"
    if score >= 3:  return "Beginner",     "📚"
    return "Novice", "🌱"
