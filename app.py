import streamlit as st
from groq import Groq
import os
import urllib.parse
import random
import requests

st.set_page_config(page_title="Ali AI", page_icon="🤖", layout="centered")

# ===== PRO CSS =====
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stApp { background: linear-gradient(135deg, #0f0f23 0%, #1a1a3a 50%, #0f0f23 100%); }
    h1 { text-align: center; color: white !important; font-size: 3rem !important;
        background: linear-gradient(90deg, #667eea, #764ba2, #f093fb);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0px !important; }
    .subtitle { text-align: center; color: #a0a0c0; font-size: 1rem; margin-bottom: 20px; }
    .stChatMessage { border-radius: 20px !important; padding: 12px 16px !important; margin-bottom: 10px !important; }
    .stButton > button { background: linear-gradient(90deg, #667eea, #764ba2) !important; color: white !important; border: none !important; border-radius: 20px !important; padding: 10px 30px !important; font-weight: bold !important; width: 100%; }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; justify-content: center; }
    .stTabs [data-baseweb="tab"] { background: #2a2a4a; color: white; border-radius: 15px; padding: 10px 25px; border: none; }
    .stTabs [aria-selected="true"] { background: linear-gradient(90deg, #667eea, #764ba2) !important; color: white !important; }
    .stTextInput > div > div > input, .stChatInput > div { border-radius: 20px !important; background: #2a2a4a !important; color: white !important; border: 1px solid #444466 !important; }
    .footer { text-align: center; color: #666688; font-size: 0.8rem; margin-top: 40px; padding: 20px; border-top: 1px solid #2a2a4a; }
    .footer b { color: #9999bb; }
    .login-box { background: #1e1e3a; padding: 30px; border-radius: 20px; border: 1px solid #333355; max-width: 400px; margin: 0 auto; }
    .memory-box { background: #1e1e3a; padding: 15px; border-radius: 15px; border: 1px solid #333355; margin-bottom: 10px; }
</style>
""", unsafe_allow_html=True)

# ===== LOGIN SYSTEM =====
# Change this code to whatever you want to share with friends
FRIENDS_CODE = "ALI123"  # <-- Share this code with your friends

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "user_memory" not in st.session_state:
    st.session_state.user_memory = {}  # Stores: likes, name, notes
if "messages" not in st.session_state:
    st.session_state.messages = []

# LOGIN SCREEN
if not st.session_state.logged_in:
    st.markdown("# 🤖 Ali AI")
    st.markdown('<div class="subtitle">Your Personal AI Assistant • Private for Friends</div>', unsafe_allow_html=True)
    st.markdown('<div class="login-box">', unsafe_allow_html=True)
    st.markdown("### 🔐 Login to Ali AI")
    st.markdown("Only friends of Ali can use this. Ask Ali for the access code.")
    name_input = st.text_input("Your Name", placeholder="e.g. Ahmed, Fatima...")
    code_input = st.text_input("Access Code", type="password", placeholder="Ask Ali for code")
    if st.button("🚀 Enter Ali AI", type="primary"):
        if not name_input:
            st.error("Please enter your name first!")
        elif code_input == FRIENDS_CODE:
            st.session_state.logged_in = True
            st.session_state.user_name = name_input.strip()
            st.session_state.messages = [{"role": "assistant", "content": f"Hey {st.session_state.user_name}! I'm Ali AI. Welcome back 👊\n\nI remember you now. What do you want to do today?"}]
            st.rerun()
        else:
            st.error("Wrong access code! Ask Ali for the correct code.")
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown('<div class="footer">Made with ❤️ by <b>Ali</b> • Ali AI © 2026</div>', unsafe_allow_html=True)
    st.stop()

# ===== MAIN APP (After Login) =====
api_key = os.environ.get("GROQ_API_KEY", "")
user_name = st.session_state.user_name
memory = st.session_state.user_memory

st.markdown("# 🤖 Ali AI")
st.markdown(f'<div class="subtitle">Welcome back, <b>{user_name}</b> • Chat • Images • Live News</div>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown(f"### 👋 Hi, {user_name}!")
    st.markdown("● Online • Ready")
    st.markdown("---")
    st.markdown("### 🧠 My Memory")
    st.markdown("Ali AI remembers what you tell it here:")
    # Memory inputs
    mem_likes = st.text_input("What do you like?", value=memory.get("likes", ""), placeholder="e.g. Cricket, Biryani, Coding")
    mem_notes = st.text_area("Anything to remember?", value=memory.get("notes", ""), placeholder="e.g. My exam is in June, I love PSL...")
    if st.button("💾 Save Memory"):
        st.session_state.user_memory["likes"] = mem_likes
        st.session_state.user_memory["notes"] = mem_notes
        st.success("Saved! Ali AI will remember this.")
    if memory.get("likes") or memory.get("notes"):
        st.markdown('<div class="memory-box">', unsafe_allow_html=True)
        if memory.get("likes"):
            st.markdown(f"❤️ **Likes:** {memory['likes']}")
        if memory.get("notes"):
            st.markdown(f"📝 **Notes:** {memory['notes']}")
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("---")
    if st.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.user_name = ""
        st.session_state.messages = []
        st.rerun()
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = [{"role": "assistant", "content": f"Hey {user_name}! Fresh start 👊 What do you want to talk about?"}]
        st.rerun()

if not api_key:
    st.warning("App is not configured yet.")
    st.stop()

client = Groq(api_key=api_key)

def web_search(query):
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

# Build memory string for AI
memory_str = ""
if memory.get("likes"):
    memory_str += f"\nUser {user_name} likes: {memory['likes']}."
if memory.get("notes"):
    memory_str += f"\nRemember about {user_name}: {memory['notes']}."

SYSTEM_PROMPT = f"""You are Ali AI, a friendly general assistant like ChatGPT.
You are talking to {user_name}. Call them by name sometimes.
{memory_str}
You talk about ANYTHING: chatting, jokes, study, cricket, movies, Islam, health, business, daily life, Urdu, English.
NEVER output code unless user EXPLICITLY says 'give me code', 'make a website', 'make an app', 'write a program'.
If user says hi/hello/salam/hey, just say hello back warmly in 1-2 lines, using their name.
Keep answers short, simple, friendly. Use Urdu/English mix if user uses Urdu.
If LIVE INFO is provided, use it.
Use their memory/likes to personalize answers when relevant.
"""

tab1, tab2 = st.tabs(["💬  Chat", "🎨  Image Studio"])

with tab1:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input(f"Ask Ali AI anything, {user_name}..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        clean = prompt.lower().strip()
        if clean in ["hi", "hi!", "hello", "hello!", "hey", "hey!", "salam", "salam!", "assalam o alaikum", "aoa", "hii", "hiii", "hi ali", "hello ali ai"]:
            reply = f"Hey {user_name}! Kya haal hai? 😊 Kaisay ho? Batao, kya baat karni hai aaj?"
            with st.chat_message("assistant"):
                st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
        elif any(w in clean for w in ["make image", "make a picture", "draw", "generate image", "image banao", "tasveer"]):
            reply = "For images, go to the 🎨 Image Studio tab on top! ✨"
            with st.chat_message("assistant"):
                st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
        else:
            with st.chat_message("assistant"):
                live_keywords = ["today", "news", "latest", "current", "score", "won", "match", "weather", "price", "who is", "what happened", "2025", "2026", "election", "cricket"]
                extra_info = ""
                if any(k in clean for k in live_keywords):
                    with st.spinner("🔍 Searching live info..."):
                        search_result = web_search(prompt)
                        if search_result:
                            extra_info = f"\n\nLIVE INFO FROM WEB:\n{search_result}"
                            st.caption("✅ Live web search used")
                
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
    st.markdown("### 🎨 Image Studio")
    st.markdown(f"Hey {user_name}, describe your dream image!")
    col1, col2 = st.columns([3, 1])
    with col1:
        img_prompt = st.text_input("Describe image", placeholder="a cute cat wearing sunglasses in Karachi...", label_visibility="collapsed")
    with col2:
        style = st.selectbox("Style", ["Realistic Photo", "Cartoon / Anime", "Cinematic", "3D Pixar Style", "Painting"], label_visibility="collapsed")
    if st.button("✨ Generate Image"):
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
            with st.spinner("🎨 Ali AI is drawing... 10-20 sec..."):
                st.image(img_url, caption=f"Made by Ali AI for {user_name}: {img_prompt}")
                st.success("Done! ✨ Try another one!")
                st.markdown(f"[⬇️ Download Image]({img_url})")

st.markdown('<div class="footer">Made with ❤️ by <b>Ali</b> • Ali AI © 2026 • Private for Friends</div>', unsafe_allow_html=True)
