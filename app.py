import streamlit as st
import google.generativeai as genai
import os

st.set_page_config(page_title="My AI", page_icon="🤖")
st.title("🤖 My Own AI - Google Gemini Version")

# Get API Key from Secrets (Hugging Face) or sidebar
api_key = os.environ.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.header("Settings")
    if api_key:
        st.success("API Key loaded ✅")
    else:
        api_key = st.text_input("Gemini API Key", type="password", help="Get it from aistudio.google.com")
    
    model_name = st.selectbox("Model", ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"])
    system_prompt = st.text_area("AI Personality", "You are a helpful, funny, friendly AI assistant made by me. Talk like a close friend, in simple English / Urdu mix if user uses Urdu. Be smart and direct.")
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

if not api_key:
    st.warning("👈 Paste your Gemini API Key in the sidebar to start.")
    st.info("How to get it: Go to aistudio.google.com -> Click 'Get API Key' -> Create API Key")
    st.stop()

genai.configure(api_key=api_key)
model = genai.GenerativeModel(model_name=model_name, system_instruction=system_prompt)

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hey! I'm your AI, powered by Gemini. Ask me anything 👊"}]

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
            if m["content"] == "Hey! I'm your AI, powered by Gemini. Ask me anything 👊":
                continue
            role = "user" if m["role"] == "user" else "model"
            history.append({"role": role, "parts": [m["content"]]})
        chat = model.start_chat(history=history)
        response = chat.send_message(prompt, stream=True)
        full_text = st.write_stream([chunk.text for chunk in response if hasattr(chunk, 'text')])
        st.session_state.messages.append({"role": "assistant", "content": full_text})
