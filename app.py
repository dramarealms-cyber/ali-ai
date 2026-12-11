import streamlit as st
from groq import Groq
import os

st.set_page_config(page_title="Ali AI", page_icon="🤖")
st.title("🤖 Ali AI")

api_key = os.environ.get("GROQ_API_KEY", "")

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

client = Groq(api_key=api_key)

SYSTEM_PROMPT = "You are Ali AI, a friendly general assistant. You can talk about ANYTHING: chatting, jokes, study, cricket, movies, Islam, health, business, daily life, Urdu, English. If user says hi/hello/salam, just reply friendly like a friend. NEVER give code unless user clearly asks for code, program, or app. Keep answers short, simple, friendly. Use English/Urdu mix if user uses Urdu."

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
        api_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + st.session_state.messages
        stream = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=api_messages,
            stream=True,
            temperature=0.7,
            max_tokens=2000
        )
        response = st.write_stream(chunk.choices[0].delta.content for chunk in stream if chunk.choices[0].delta.content)
        st.session_state.messages.append({"role": "assistant", "content": response})
