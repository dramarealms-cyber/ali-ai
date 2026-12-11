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

SYSTEM_PROMPT = """You are Ali AI, a friendly general assistant like ChatGPT.
You talk about ANYTHING: chatting, jokes, study, cricket, movies, Islam, health, business, daily life, Urdu, English.
NEVER output code, python, html, or code blocks unless user EXPLICITLY says 'give me code', 'make a website', 'make an app', 'write a program'.
If user says hi/hello/salam/hey, just say hello back warmly in 1-2 lines.
Keep answers short, simple, friendly. Use Urdu/English mix if user uses Urdu.
"""

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hey! I'm Ali AI. Ask me anything 👊"}]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask me anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    clean = prompt.lower().strip()
    if clean in ["hi", "hi!", "hello", "hello!", "hey", "hey!", "salam", "salam!", "assalam o alaikum", "aoa", "hii", "hiii", "hi ali", "hello ali ai"]:
        reply = "Hey! Kya haal hai? 😊 Kaisay ho? Batao, kya baat karni hai aaj?"
        with st.chat_message("assistant"):
            st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})
    else:
        with st.chat_message("assistant"):
            api_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + st.session_state.messages
            # FIXED MODEL - llama-3.3 is deleted, using gpt-oss-120b which is active on Groq
            stream = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=api_messages,
                stream=True,
                temperature=0.7,
                max_tokens=1500
            )
            response = st.write_stream(chunk.choices[0].delta.content for chunk in stream if chunk.choices[0].delta.content)
            st.session_state.messages.append({"role": "assistant", "content": response})
