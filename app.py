import streamlit as st
import google.generativeai as genai
import os

st.set_page_config(page_title="Ali AI", page_icon="🤖")
st.title("🤖 Ali AI")

# Get API Key from Secrets (hidden) - friends never see this
api_key = os.environ.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.header("Settings")
    if api_key:
        st.success("Online ✅")
    else:
        api_key = st.text_input("API Key", type="password")
    
    model_name = st.selectbox("Model", ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"], label_visibility="collapsed")
    system_prompt = st.text_area("AI Personality", "You are Ali AI, a helpful, funny, friendly AI assistant made by Ali. Talk like a close friend, in simple English / Urdu mix if user uses Urdu. Be smart and direct.", label_visibility="collapsed")
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

if not api_key:
    st.warning("App is not configured yet.")
    st.stop()

genai.configure(api_key=api_key)
model = genai.GenerativeModel(model_name=model_name, system_instruction=system_prompt)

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
