import streamlit as st
import requests
from datetime import datetime

# ========== Page Configuration ==========
st.set_page_config(
    page_title="🛡 TRACUP Security Assistant",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ========== Custom Styles ==========
st.markdown("""
<style>
.stChatInput { position: fixed; bottom: 1rem; left: 50%; transform: translateX(-50%); width: 85%; max-width: 800px; background: #0e1117; border: 1px solid #2a2d35; border-radius: 24px; padding: 12px 20px; }
.stChatMessage { padding: 1rem 1.5rem; border-radius: 18px; margin-bottom: 12px; }
[data-testid="stChatMessage"]:has(.user-message) { background: #1a1d25; }
[data-testid="stChatMessage"]:has(.bot-message) { background: #1a2a3a; }
.centered {text-align: center;}
</style>
""", unsafe_allow_html=True)

# ========== Utility Functions ==========
def flatten_for_display(data):
    """Convert nested lists/dicts into flat strings for display."""
    import pandas as pd
    if isinstance(data, list) and data and isinstance(data[0], dict):
        df = pd.json_normalize(data, sep='_')
    elif isinstance(data, dict):
        df = pd.json_normalize([data], sep='_')
    else:
        return str(data)
    for col in df.columns:
        df[col] = df[col].apply(lambda x: str(x) if isinstance(x, (dict, list)) else x)
    return df

# ========== Display Components ==========
def display_response(content):
    # Case 1: LLM reply as string or dict with single 'message'
    if isinstance(content, dict) and "message" in content and len(content) == 1:
        st.markdown(content["message"], unsafe_allow_html=True)
    elif isinstance(content, str):
        st.markdown(content, unsafe_allow_html=True)
    # Case 2: Fallback for lists/dicts (legacy, error, or dev mode)
    elif isinstance(content, dict) or (isinstance(content, list) and content and isinstance(content[0], dict)):
        df = flatten_for_display(content)
        if hasattr(df, "columns"):
            st.dataframe(df, use_container_width=True)
        else:
            st.write(df)
    elif isinstance(content, list):
        for item in content:
            st.write(item)
    else:
        st.write(content)

# ========== Chat History ==========
def render_chat():
    for msg in st.session_state.history:
        role = msg["role"]
        content = msg["content"]
        with st.chat_message(role):
            if role == "user":
                st.markdown(f'<div class="user-message">{content}</div>', unsafe_allow_html=True)
            else:
                display_response(content)

# ========== Session Initialization ==========
if "history" not in st.session_state:
    st.session_state.history = []

# ========== Header ==========
st.title("🛡 TRACUP Security Assistant")
st.caption("AI-powered security operations assistant | v2.1")
st.divider()

# ========== Main Chat Interface ==========
render_chat()

# ========== Centered Input Area ==========
if prompt := st.chat_input("Ask about patrols, agents, or security operations..."):
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.spinner("🔍 Analyzing security data..."):
        try:
            res = requests.post(
                "http://localhost:8000/chat",
                json={"message": prompt},
                timeout=20
            )
            # Accept either {"message": "..."} or error payload
            bot_reply = res.json() if res.status_code == 200 else {
                "message": f"⚠ Backend error ({res.status_code})"
            }
        except Exception as e:
            bot_reply = {"message": f"🚨 Connection error: {str(e)}"}
    st.session_state.history.append({"role": "assistant", "content": bot_reply})
    st.rerun()

# ========== Footer ==========
st.divider()
st.caption(
    f"<div class='centered'>TRACUP Security Platform • AI Assistant • {datetime.now().strftime('%Y-%m-%d %H:%M')}</div>",
    unsafe_allow_html=True)
