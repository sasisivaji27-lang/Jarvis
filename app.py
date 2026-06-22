import streamlit as st
from brain import think
from memory import save_message, get_history, clear_history
from voice import transcribe, speak

st.set_page_config(page_title="J.A.R.V.I.S", page_icon="⚙️", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #050a14; }
    section[data-testid="stSidebar"] { background-color: #070e1c; }
    .stChatMessage { background-color: #0a1628 !important; border: 1px solid #1a3a5c; border-radius: 10px; }
    h1 { color: #00aaff; text-align: center; font-family: 'Courier New', monospace; letter-spacing: 8px; }
    p, .stMarkdown { color: #a0c4ff; }
    .stChatInput textarea { background-color: #0a1628 !important; color: #00aaff !important; border: 1px solid #1a3a5c !important; }
    .stAudio { margin-top: 8px; }
</style>
""", unsafe_allow_html=True)

st.title("J.A.R.V.I.S")
st.caption("Just A Rather Very Intelligent System")

with st.sidebar:
    st.markdown("### ⚙️ System")
    st.markdown("**Brain:** LLaMA 3.3 70B")
    st.markdown("**Voice:** gTTS · British English")
    st.markdown("**Memory:** Supabase")
    st.divider()
    if st.button("🗑️ Clear Memory", use_container_width=True):
        clear_history()
        st.rerun()

# Load messages — always fresh from Supabase
messages = get_history()

# If last message is unanswered — generate reply
if messages and messages[-1]["role"] == "user":
    for msg in messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    with st.chat_message("assistant"):
        with st.spinner("..."):
            reply = think(messages)
        st.write(reply)
        audio_bytes = speak(reply)
        st.audio(audio_bytes, format="audio/mp3", autoplay=True)
    save_message("assistant", reply)
else:
    for msg in messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

# Mic input
audio = st.audio_input("🎙️ Tap mic to speak")
if audio:
    user_text = transcribe(audio.read())
    if user_text.strip():
        save_message("user", user_text)
        st.rerun()

# Text input
if prompt := st.chat_input("Type to Jarvis..."):
    save_message("user", prompt)
    st.rerun()
