"""
AI Chat Assistant page — conversational interview coach.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
from utils import apply_custom_css

st.set_page_config(page_title="AI Chat · AI Interview", page_icon="💬", layout="wide")
apply_custom_css()

if "user" not in st.session_state:
    st.warning("Please log in first.")
    st.stop()

user = st.session_state["user"]

# Init chat history
if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = []

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<h1 style="font-size:1.9rem;font-weight:800;color:white;margin-bottom:4px;">
    💬 AI Interview Coach
</h1>
<p style="color:rgba(255,255,255,0.5);margin-bottom:20px;">
    Ask anything about interviews, career advice, technical concepts, or practice Q&A.
</p>
<hr style="border:none;height:1px;
           background:linear-gradient(90deg,transparent,#6C63FF,#4ECDC4,transparent);
           margin-bottom:20px;">
""", unsafe_allow_html=True)

main_col, side_col = st.columns([3, 1])

with side_col:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("#### 💡 Quick Prompts")
    quick_prompts = [
        "How do I answer 'Tell me about yourself'?",
        "Explain Big O notation",
        "What is system design?",
        "How to handle salary negotiation?",
        "STAR method explained",
        "Common Python interview questions",
        "How to prepare for FAANG?",
        "Explain REST vs GraphQL",
        "Tips for coding interviews",
        "How to explain a gap in employment?",
    ]
    for prompt in quick_prompts:
        if st.button(prompt, key=f"qp_{prompt[:20]}", use_container_width=True):
            st.session_state["pending_prompt"] = prompt
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("#### ⚙️ Chat Settings")
    st.markdown(f"""
    <div style="color:rgba(255,255,255,0.6);font-size:0.82rem;">
        <div style="margin-bottom:6px;">🤖 <b>AI Model:</b> Grok / Gemini</div>
        <div style="margin-bottom:6px;">💬 <b>Messages:</b>
            {len(st.session_state['chat_messages'])}</div>
        <div>👤 <b>User:</b> {user['name']}</div>
    </div>""", unsafe_allow_html=True)
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state["chat_messages"] = []
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

with main_col:
    # Chat container
    chat_container = st.container()
    with chat_container:
        if not st.session_state["chat_messages"]:
            st.markdown(f"""
            <div style="text-align:center;padding:40px 20px;">
                <div style="font-size:3.5rem;margin-bottom:12px;">🤖</div>
                <h3 style="color:white;margin:0;">Hi {user['name'].split()[0]}!</h3>
                <p style="color:rgba(255,255,255,0.5);margin-top:8px;font-size:0.95rem;">
                    I'm your AI interview coach. Ask me anything about interviews,
                    technical concepts, or career advice.
                </p>
                <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:20px;">
                    <span style="background:rgba(108,99,255,0.2);color:#a8a4ff;
                                 padding:6px 14px;border-radius:20px;font-size:0.82rem;
                                 border:1px solid rgba(108,99,255,0.3);">💻 Technical Help</span>
                    <span style="background:rgba(78,205,196,0.2);color:#4ECDC4;
                                 padding:6px 14px;border-radius:20px;font-size:0.82rem;
                                 border:1px solid rgba(78,205,196,0.3);">🤝 HR Advice</span>
                    <span style="background:rgba(255,107,107,0.2);color:#FF6B6B;
                                 padding:6px 14px;border-radius:20px;font-size:0.82rem;
                                 border:1px solid rgba(255,107,107,0.3);">📝 Mock Practice</span>
                </div>
            </div>""", unsafe_allow_html=True)
        else:
            for msg in st.session_state["chat_messages"]:
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div style="display:flex;justify-content:flex-end;margin-bottom:12px;">
                        <div style="background:rgba(108,99,255,0.25);border:1px solid rgba(108,99,255,0.4);
                                    border-radius:16px 16px 4px 16px;padding:12px 16px;
                                    max-width:75%;color:white;font-size:0.9rem;line-height:1.5;">
                            {msg['content']}
                        </div>
                        <div style="font-size:1.5rem;margin-left:8px;margin-top:4px;">🧑</div>
                    </div>""", unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="display:flex;margin-bottom:12px;">
                        <div style="font-size:1.5rem;margin-right:8px;margin-top:4px;">🤖</div>
                        <div style="background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.12);
                                    border-radius:16px 16px 16px 4px;padding:12px 16px;
                                    max-width:75%;color:rgba(255,255,255,0.88);
                                    font-size:0.9rem;line-height:1.6;">
                            {msg['content'].replace(chr(10), '<br>')}
                        </div>
                    </div>""", unsafe_allow_html=True)

    # Input area
    st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)
    input_col, btn_col = st.columns([5, 1])

    # Handle quick prompt injection
    default_input = st.session_state.pop("pending_prompt", "")

    with input_col:
        user_input = st.text_input(
            "Message",
            value=default_input,
            placeholder="Ask about interviews, technical concepts, career advice…",
            label_visibility="collapsed",
            key="chat_input",
        )
    with btn_col:
        send = st.button("Send ➤", use_container_width=True, type="primary")

    if send and user_input.strip():
        msg_text = user_input.strip()
        st.session_state["chat_messages"].append({"role": "user", "content": msg_text})

        with st.spinner("🤖 Thinking…"):
            try:
                from evaluation import chat_with_ai
                reply = chat_with_ai(
                    messages=st.session_state["chat_messages"][:-1],
                    user_message=msg_text,
                )
            except Exception as e:
                reply = f"Sorry, I encountered an error: {e}. Please check your API key."

        st.session_state["chat_messages"].append({"role": "assistant", "content": reply})
        st.rerun()
