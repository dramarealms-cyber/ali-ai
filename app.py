import streamlit as st
from groq import Groq
import os
import urllib.parse
import random
import requests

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

def web_search(query):
    """Free web search via DuckDuckGo - no key needed"""
    try:
        url = f"https://api.duckduckgo.com/?q={urllib.parse.quote(query)}&format=json&no_html=1&skip_disambig=1"
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        data = r.json()
        results = []
        if data.get("AbstractText"):
            results.append(data["AbstractText"])
        for topic in data.get("RelatedTopics", [])[:4]:
            if isinstance(topic, dict) and "Text" in topic:
                results.append(topic["Text"])
        if results:
            return "\n".join(results[:4])
        return ""
    except:
        return ""

SYSTEM_PROMPT = """You are Ali AI, a friendly general assistant like ChatGPT.
You talk about ANYTHING: chatting, jokes, study, cricket, movies, Islam, health, business, daily life, Urdu, English.
NEVER output code unless user EXPLICITLY says 'give me code', 'make a website', 'make an app', 'write a program'.
If user says hi/hello/salam/hey, just say hello back warmly in 1-2 lines.
Keep answers short, simple, friendly. Use Urdu/English mix if user uses Urdu.
If LIVE INFO is provided below, use it to answer - it is today's real info.
"""

tab1, tab2 = st.tabs(["💬 Chat", "🎨 Image Generator"])

with tab1:
    if "messages" not in st.session_state:
        st.session_state.messages = [{"role": "assistant", "content": "Hey! I'm Ali AI. Ask me anything 👊 I can now search the web for live news & scores!"}]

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
        elif any(w in clean for w in ["make image", "make a picture", "draw", "generate image", "image banao", "tasveer"]):
            reply = "For images, go to the 🎨 Image Generator tab on top!"
            with st.chat_message("assistant"):
                st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
        else:
            with st.chat_message("assistant"):
                # AUTO WEB SEARCH - if question is about live / today / news / score
                live_keywords = ["today", "news", "latest", "current", "score", "won", "match", "weather", "price", "who is", "what happened", "2025", "2026", "election", "cricket"]
                extra_info = ""
                if any(k in clean for k in live_keywords):
                    with st.spinner("🔍 Ali AI is searching the web for live info..."):
                        search_result = web_search(prompt)
                        if search_result:
                            extra_info = f"\n\nLIVE INFO FROM WEB (use this):\n{search_result}"
                            st.caption("✅ Used live web search for this answer")
                
                api_messages = [{"role": "system", "content": SYSTEM_PROMPT + extra_info}] + st.session_state.messages
                stream = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=api_messages,
                    stream=True,
                    temperature=0.7,
                    max_tokens=1500
                )
                response = st.write_stream(chunk.choices[0].delta.content for chunk in stream if chunk.choices[0].delta.content)
                st.session_state.messages.append({"role": "assistant", "content": response})

with tab2:
    st.subheader("🎨 Make any image with Ali AI")
    st.write("Type what you want, e.g. *'a cat sitting on a bike in Karachi at sunset'*")
    img_prompt = st.text_input("What image do you want?", placeholder="a cute cat wearing sunglasses...")
    style = st.selectbox("Style", ["Realistic Photo", "Cartoon / Anime", "Cinematic", "3D Pixar Style", "Painting"])
    if st.button("✨ Generate Image", type="primary"):
        if not img_prompt:
            st.warning("Please type what image you want first!")
        else:
            style_map = {
                "Realistic Photo": "realistic photo, highly detailed, 8k",
                "Cartoon / Anime": "cartoon anime style, colorful",
                "Cinematic": "cinematic, dramatic lighting, movie style",
                "3D Pixar Style": "3D pixar style, cute, high quality",
                "Painting": "beautiful oil painting, artistic"
            }
            full_prompt = f"{img_prompt}, {style_map[style]}"
            encoded = urllib.parse.quote(full_prompt)
            seed = random.randint(1, 999999)
            img_url = f"https://image.pollinations.ai/prompt/{encoded}?width=1024&height=1024&seed={seed}&nologo=true"
            with st.spinner("Ali AI is drawing... please wait 10-20 sec..."):
                st.image(img_url, caption=f"Made by Ali AI: {img_prompt}")
                st.success("Done! Want another one? Change the prompt and generate again.")
                st.markdown(f"[Download Image]({img_url})")
