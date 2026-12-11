import streamlit as st
from groq import Groq
import os
import urllib.parse
import random
import requests

st.set_page_config(page_title="Ali AI Pro", page_icon="🤖", layout="centered")

# ===== FIXED TITLE CSS - No gradient clip, always visible =====
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stApp { background: linear-gradient(135deg, #0f0f23 0%, #1a1a3a 50%, #0f0f23 100%); }
    .main-title {
        text-align: center;
        color: #ffffff !important;
        font-size: 48px !important;
        font-weight: 800 !important;
        line-height: 1.1 !important;
        margin: 10px 0 5px 0 !important;
    }
    .main-title .pro-badge {
        color: #FFD700;
        font-size: 22px;
        vertical-align: middle;
        background: #2a2a00;
        padding: 4px 12px;
        border-radius: 20px;
        border: 1px solid #FFD700;
        margin-left: 8px;
    }
    .subtitle { text-align: center; color: #a0a0c0; font-size: 1rem; margin-bottom: 20px; }
    .stChatMessage { border-radius: 20px !important; padding: 12px 16px !important; margin-bottom: 10px !important; }
    .stButton > button { background: linear-gradient(90deg, #667eea, #764ba2) !important; color: white !important; border: none !important; border-radius: 20px !important; padding: 10px 30px !important; font-weight: bold !important; width: 100%; }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; justify-content: center; }
    .stTabs [data-baseweb="tab"] { background: #2a2a4a; color: white; border-radius: 15px; padding: 10px 25px; border: none; }
    .stTabs [aria-selected="true"] { background: linear-gradient(90deg, #667eea, #764ba2) !important; color: white !important; }
    .stTextInput > div > div > input, .stChatInput > div { border-radius: 20px !important; background: #2a2a4a !important; color: white !important; border: 1px solid #444466 !important; }
    .footer { text-align: center; color: #666688; font-size: 0.8rem; margin-top: 40px; padding: 20px; border-top: 1px solid #2a2a4a; }
    .footer b { color: #9999bb; }
    .login-box { background: #1e1e3a; padding: 30px; border-radius: 20px; border: 1px solid #333355; max-width: 450px; margin: 0 auto; }
    .pro-box { background: #2a2a00; padding: 20px; border-radius: 15px; border: 1px solid #FFD700; margin: 15px 0; text-align: center; }
    .free-box { background: #1e1e3a; padding: 15px; border-radius: 15px; border: 1px solid #333355; margin: 10px 0; }
</style>
""", unsafe_allow_html=True)

FREE_CODE = "ALI123"
PRO_CODE = "ALI-PRO-500"
FREE_MSG_LIMIT = 10
FREE_IMG_LIMIT = 3
PRO_PRICE = "Rs. 500/month"
JAZZCASH_NUMBER = "03XX-XXXXXXX"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "user_plan" not in st.session_state:
    st.session_state.user_plan = "free"
if "user_memory" not in st.session_state:
    st.session_state.user_memory = {}
if "messages" not in st.session_state:
    st.session_state.messages = []
if "msg_count" not in st.session_state:
    st.session_state.msg_count = 0
if "img_count" not in st.session_state:
    st.session_state.img_count = 0

# ===== LOGIN =====
if not st.session_state.logged_in:
    st.markdown('<div class="main-title">🤖 Ali AI <span class="pro-badge">PRO</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Your Personal AI • Chat • Images • Live News</div>', unsafe_allow_html=True)
    st.markdown('<div class="login-box">', unsafe_allow_html=True)
    st.markdown("### 🔐 Login to Ali AI")
    name_input = st.text_input("Your Name", placeholder="e.g. Ahmed...")
    code_input = st.text_input("Access Code", type="password", placeholder="Free: ALI123 | Pro: Ask Ali")
    if st.button("🚀 Enter Ali AI", type="primary"):
        if not name_input:
            st.error("Please enter your name!")
        elif code_input == FREE_CODE:
            st.session_state.logged_in = True
            st.session_state.user_name = name_input.strip()
            st.session_state.user_plan = "free"
            st.session_state.messages = [{"role": "assistant", "content": f"Hey {name_input}! Welcome to Ali AI FREE plan 👊\n\nYou have {FREE_MSG_LIMIT} chats + {FREE_IMG_LIMIT} images today. Upgrade to Pro for unlimited!"}]
            st.rerun()
        elif code_input == PRO_CODE:
            st.session_state.logged_in = True
            st.session_state.user_name = name_input.strip()
            st.session_state.user_plan = "pro"
            st.session_state.messages = [{"role": "assistant", "content": f"Hey {name_input}! Welcome to Ali AI PRO 👑\n\nUnlimited chats + unlimited images + priority. Enjoy!"}]
            st.rerun()
        else:
            st.error("Wrong code! Ask Ali for Free or Pro code.")
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown('<div class="pro-box">', unsafe_allow_html=True)
    st.markdown(f"### 👑 Ali AI PRO - {PRO_PRICE}")
    st.markdown(f"✅ Unlimited Chats  •  ✅ Unlimited Images  •  ✅ Live News + Memory")
    st.markdown(f"**To get Pro:** Send {PRO_PRICE} on JazzCash / Easypaisa to **{JAZZCASH_NUMBER}** and WhatsApp Ali for Pro code.")
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div class="free-box">', unsafe_allow_html=True)
    st.markdown("### 🆓 Free Plan")
    st.markdown(f"• {FREE_MSG_LIMIT} chats per day  •  {FREE_IMG_LIMIT} images per day  •  Code: `ALI123`")
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div class="footer">Made with ❤️ by <b>Ali</b> • Ali AI © 2026</div>', unsafe_allow_html=True)
    st.stop()

# ===== MAIN APP =====
api_key = os.environ.get("GROQ_API_KEY", "")
user_name = st.session_state.user_name
is_pro = st.session_state.user_plan == "pro"
memory = st.session_state.user_memory

# FIXED TITLE - Shows correctly for both Free and Pro
if is_pro:
    st.markdown('<div class="main-title">🤖 Ali AI <span class="pro-badge">PRO</span></div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="main-title">🤖 Ali AI</div>', unsafe_allow_html=True)

st.markdown(f'<div class="subtitle">Welcome back, <b>{user_name}</b> • {"👑 PRO - Unlimited" if is_pro else f"🆓 FREE - {st.session_state.msg_count}/{FREE_MSG_LIMIT} chats used today"} • Chat • Images • Live News</div>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown(f"### 👋 Hi, {user_name}!")
    if is_pro:
        st.markdown("👑 **PRO Plan** - Unlimited ✅")
    else:
        st.markdown(f"🆓 **FREE Plan**")
        st.progress(st.session_state.msg_count / FREE_MSG_LIMIT)
        st.markdown(f"Chats used: {st.session_state.msg_count}/{FREE_MSG_LIMIT}")
        st.markdown(f"Images used: {st.session_state.img_count}/{FREE_IMG_LIMIT}")
        if st.button("👑 Upgrade to Pro"):
            st.session_state.show_upgrade = True
    st.markdown("---")
    st.markdown("### 🧠 My Memory")
    mem_likes = st.text_input("What do you like?", value=memory.get("likes", ""), placeholder="e.g. Cricket, Biryani")
    mem_notes = st.text_area("Anything to remember?", value=memory.get("notes", ""), placeholder="e.g. My exam is in June...")
    if st.button("💾 Save Memory"):
        st.session_state.user_memory["likes"] = mem_likes
        st.session_state.user_memory["notes"] = mem_notes
        st.success("Saved!")
    st.markdown("---")
    if st.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.user_name = ""
        st.session_state.messages = []
        st.session_state.msg_count = 0
        st.session_state.img_count = 0
        st.rerun()
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = [{"role": "assistant", "content": f"Hey {user_name}! Fresh start 👊"}]
        st.rerun()

if not is_pro and st.session_state.get("show_upgrade"):
    st.markdown('<div class="pro-box">', unsafe_allow_html=True)
    st.markdown(f"### 👑 Upgrade to Ali AI PRO - {PRO_PRICE}")
    st.markdown(f"Send {PRO_PRICE} on JazzCash / Easypaisa to **{JAZZCASH_NUMBER}**")
    st.markdown("Then WhatsApp Ali and he will send you the Pro code.")
    if st.button("Close"):
        st.session_state.show_upgrade = False
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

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

memory_str = ""
if memory.get("likes"):
    memory_str += f"\nUser {user_name} likes: {memory['likes']}."
if memory.get("notes"):
    memory_str += f"\nRemember about {user_name}: {memory['notes']}."

SYSTEM_PROMPT = f"""You are Ali AI, friendly general assistant.
You are talking to {user_name}. {memory_str}
Talk about ANYTHING. NEVER output code unless user EXPLICITLY says 'give me code', 'make website', 'make app'.
If user says hi/hello/salam, reply warmly in 1-2 lines using their name.
Keep answers short, friendly. Use Urdu/English mix if user uses Urdu.
If LIVE INFO provided, use it.
"""

tab1, tab2 = st.tabs(["💬  Chat", "🎨  Image Studio"])

with tab1:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    if prompt := st.chat_input(f"Ask Ali AI anything, {user_name}..."):
        if not is_pro and st.session_state.msg_count >= FREE_MSG_LIMIT:
            st.warning(f"🆓 Free limit reached! You used {FREE_MSG_LIMIT} chats today.")
            st.session_state.show_upgrade = True
            st.rerun()
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        clean = prompt.lower().strip()
        if clean in ["hi", "hi!", "hello", "hello!", "hey", "hey!", "salam", "salam!", "assalam o alaikum", "aoa", "hii", "hiii", "hi ali", "hello ali ai"]:
            reply = f"Hey {user_name}! Kya haal hai? 😊 Kaisay ho?"
            with st.chat_message("assistant"):
                st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
        elif any(w in clean for w in ["make image", "make a picture", "draw", "generate image", "image banao", "tasveer"]):
            reply = "Go to 🎨 Image Studio tab! ✨"
            with st.chat_message("assistant"):
                st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
        else:
            with st.chat_message("assistant"):
                live_keywords = ["today", "news", "latest", "current", "score", "won", "match", "weather", "price", "who is", "what happened", "2025", "2026", "election", "cricket"]
                extra_info = ""
                if any(k in clean for k in live_keywords):
                    with st.spinner("🔍 Searching live info..."):
                        sr = web_search(prompt)
                        if sr:
                            extra_info = f"\n\nLIVE INFO:\n{sr}"
                api_messages = [{"role": "system", "content": SYSTEM_PROMPT + extra_info}] + st.session_state.messages
                stream = client.chat.completions.create(model="openai/gpt-oss-120b", messages=api_messages, stream=True, temperature=0.7, max_tokens=1500)
                response = st.write_stream(chunk.choices[0].delta.content for chunk in stream if chunk.choices[0].delta.content)
                st.session_state.messages.append({"role": "assistant", "content": response})
                if not is_pro:
                    st.session_state.msg_count += 1

with tab2:
    st.markdown("### 🎨 Image Studio")
    if not is_pro:
        st.markdown(f"🆓 Free: {st.session_state.img_count}/{FREE_IMG_LIMIT} images used today")
    img_prompt = st.text_input("Describe image", placeholder="a cute cat wearing sunglasses in Karachi...", label_visibility="collapsed")
    style = st.selectbox("Style", ["Realistic Photo", "Cartoon / Anime", "Cinematic", "3D Pixar Style", "Painting"], label_visibility="collapsed")
    if st.button("✨ Generate Image"):
        if not is_pro and st.session_state.img_count >= FREE_IMG_LIMIT:
            st.warning(f"🆓 Free image limit reached! Upgrade to Pro for unlimited images.")
            st.session_state.show_upgrade = True
            st.rerun()
        if not img_prompt:
            st.warning("Type what image you want first!")
        else:
            style_map = {"Realistic Photo": "realistic photo, highly detailed, 8k", "Cartoon / Anime": "cartoon anime style, colorful", "Cinematic": "cinematic, dramatic lighting, movie style", "3D Pixar Style": "3D pixar style, cute, high quality", "Painting": "beautiful oil painting, artistic"}
            full_prompt = f"{img_prompt}, {style_map[style]}"
            encoded = urllib.parse.quote(full_prompt)
            seed = random.randint(1, 999999)
            img_url = f"https://image.pollinations.ai/prompt/{encoded}?width=1024&height=1024&seed={seed}&nologo=true"
            with st.spinner("🎨 Ali AI is drawing..."):
                st.image(img_url, caption=f"Made by Ali AI for {user_name}: {img_prompt}")
                st.success("Done! ✨")
                st.markdown(f"[⬇️ Download Image]({img_url})")
                if not is_pro:
                    st.session_state.img_count += 1

st.markdown('<div class="footer">Made with ❤️ by <b>Ali</b> • Ali AI PRO © 2026 • Private for Friends</div>', unsafe_allow_html=True)
