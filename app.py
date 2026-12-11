import streamlit as st
import google.generativeai as genai
import os

st.set_page_config(page_title="Ali AI", page_icon="🤖")
st.title("🤖 Ali AI")

api_key = os.environ.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.header("Settings")
    if api_key:
        st.success("Online ✅")
    else:
        api_key = st.text_input("API Key", type="password")
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

if not api_key:
    st.warning("App is not configured yet.")
    st.stop()

# FIXED SYSTEM PROMPT - NO CODING UNLESS ASKED
SYSTEM_PROMPT = """You are Ali AI, a friendly general assistant like ChatGPT.
You can talk about ANYTHING: chatting, jokes, study, cricket, movies, Islam, health, business, daily life, Urdu, English.

RULES:
1. If user says hi / hello / salam, just reply friendly like a friend, DO NOT give code.
2. NEVER give code unless user clearly asks for code, program, function, or app.
3. Keep answers short, simple, and friendly. Use English / Urdu mix if user uses Urdu.
4. Do not start answers with code blocks.
"""

genai.configure(api_key=api_key)
model = genai.GenerativeModel(model_name="gemini-2.0-flash", system_instruction=SYSTEM_PROMPT)

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hey! I'm Ali AI. Ask me anything 👊"}]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask me anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        history = []
        for m in st.session_state.messages[:-1]:
            if m["content"] == "Hey! I'm Ali AI. Ask me anything 👊":
                continue
            role = "user" if m["role"] == "user" else "model"
            history.append({"role": role, "parts": [m["content"]]})
        chat = model.start_chat(history=history)
        response = chat.send_message(prompt, stream=True)
        full_text = st.write_stream([chunk.text for chunk in response if hasattr(chunk, 'text')])
        st.session_state.messages.append({"role": "assistant", "content": full_text})
