import streamlit as st
from groq import Groq
import os
import urllib.parse
import random
import requests
import streamlit.components.v1 as components

st.set_page_config(page_title="Algor AI Pro", page_icon="🤖", layout="centered")

# ===== ANIMATED TITLE + WATERMARK + SOUND CSS =====
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stApp { background: linear-gradient(135deg, #0f0f23 0%, #1a1a3a 50%, #0f0f23 100%); overflow-x: hidden; }
    .block-container { padding-top: 1rem !important; }

    /* WATERMARK - Top half of screen, faint Algor AI */
    .watermark {
        position: fixed;
        top: 5%;
        left: 50%;
        transform: translateX(-50%);
        font-size: 140px;
        font-weight: 900;
        color: rgba(255,255,255,0.04);
        letter-spacing: 10px;
        z-index: 0;
        pointer-events: none;
        white-space: nowrap;
        user-select: none;
    }
    .watermark2 {
        position: fixed;
        top: 18%;
        left: 50%;
        transform: translateX(-50%) rotate(-5deg);
        font-size: 60px;
        font-weight: 800;
        color: rgba(102,126,234,0.06);
        letter-spacing: 20px;
        z-index: 0;
        pointer-events: none;
        white-space: nowrap;
    }

    /* ANIMATED FLIPPING TITLE */
    .title-wrap {
        text-align: center;
        perspective: 800px;
        margin: 10px 0 5px 0;
        position: relative;
        z-index: 2;
    }
    .logo-img { width: 110px; height: 110px; border-radius: 28px; box-shadow: 0 0 25px rgba(102,126,234,0.7); animation: slideUp 0.9s ease-out; margin-bottom: 5px; }
    .animated-title {
        display: inline-block;
        font-size: 52px;
        font-weight: 900;
        letter-spacing: 2px;
        color: #ffffff;
        animation: slideUp 0.9s ease-out;
        text-shadow: 0 0 20px rgba(102,126,234,0.5);
    }
    @keyframes slideUp {
        0% { transform: translateY(60px); opacity: 0; }
        100% { transform: translateY(0px); opacity: 1; }
    }
    .pro-badge-anim {
        display: inline-block;
        color: #FFD700;
        font-size: 20px;
        background: #2a2a00;
        padding: 6px 16px;
        border-radius: 20px;
        border: 1px solid #FFD700;
        margin-left: 10px;
        vertical-align: middle;
        animation: pulseGold 2s infinite;
    }
    @keyframes pulseGold {
        0%, 100% { transform: scale(1); box-shadow: 0 0 0px #FFD700; }
        50% { transform: scale(1.08); box-shadow: 0 0 18px #FFD700; }
    }
    .subtitle { text-align: center; color: #a0a0c0; font-size: 1rem; margin-bottom: 20px; position: relative; z-index: 2; }
    .stChatMessage { border-radius: 20px !important; padding: 12px 16px !important; margin-bottom: 10px !important; position: relative; z-index: 2; }
    .stButton > button { background: linear-gradient(90deg, #667eea, #764ba2) !important; color: white !important; border: none !important; border-radius: 20px !important; padding: 10px 30px !important; font-weight: bold !important; width: 100%; transition: transform 0.1s; }
    .stButton > button:active { transform: scale(0.97); }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; justify-content: center; }
    .stTabs [data-baseweb="tab"] { background: #2a2a4a; color: white; border-radius: 15px; padding: 10px 25px; border: none; }
    .stTabs [aria-selected="true"] { background: linear-gradient(90deg, #667eea, #764ba2) !important; color: white !important; }
    /* INPUTS - LIGHT & CLEAR */
    .stTextInput > div > div > input, .stTextArea textarea, .stSelectbox > div > div, .stChatInput > div {
        border-radius: 14px !important; background: #ffffff !important; color: #111111 !important;
        border: 2px solid #667eea !important; font-size: 16px !important; font-weight: 500 !important;
    }
    .stTextInput > div > div > input::placeholder, .stTextArea textarea::placeholder { color: #777777 !important; opacity: 1 !important; }
    .stChatInput input { background: #ffffff !important; color: #111111 !important; }
    .stChatInput input::placeholder { color: #777777 !important; opacity: 1 !important; }
    .stTextInput label, .stTextArea label, .stSelectbox label { color: #ffffff !important; font-weight: 700 !important; font-size: 15px !important; }
    input:focus, textarea:focus { border-color: #FFD700 !important; box-shadow: 0 0 0 2px rgba(255,215,0,0.4) !important; outline: none !important; }
    .footer { text-align: center; color: #666688; font-size: 0.8rem; margin-top: 40px; padding: 20px; border-top: 1px solid #2a2a4a; position: relative; z-index: 2; }
    .footer b { color: #9999bb; }
    .login-box { background: #1e1e3a; padding: 30px; border-radius: 20px; border: 1px solid #333355; max-width: 450px; margin: 0 auto; position: relative; z-index: 2; }
    .pro-box { background: #2a2a00; padding: 20px; border-radius: 15px; border: 1px solid #FFD700; margin: 15px 0; text-align: center; position: relative; z-index: 2; }
    .free-box { background: #1e1e3a; padding: 15px; border-radius: 15px; border: 1px solid #333355; margin: 10px 0; position: relative; z-index: 2; }

    /* INFO AFTER LOGIN - CLEAR CARDS */
    .info-card { background: #ffffff !important; color: #111111 !important; border-radius: 14px !important; padding: 14px 16px !important; border: 2px solid #667eea !important; margin: 10px 0 !important; }
    .info-card b, .info-card strong { color: #111111 !important; }
    .info-card p, .info-card div, .info-card span { color: #111111 !important; }
    .free-badge { background: #FFF3CD !important; color: #111111 !important; padding: 10px 14px !important; border-radius: 12px !important; border: 2px solid #FFD700 !important; font-weight: 700 !important; font-size: 15px !important; text-align: center; }
    .pro-badge-big { background: #FFD700 !important; color: #111111 !important; padding: 10px 14px !important; border-radius: 12px !important; font-weight: 800 !important; text-align: center; }
    [data-testid="stSidebar"] { background: #1a1a3a !important; }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] div, [data-testid="stSidebar"] span, [data-testid="stSidebar"] label { color: #ffffff !important; }
    [data-testid="stSidebar"] .info-card p, [data-testid="stSidebar"] .info-card div, [data-testid="stSidebar"] .info-card span { color: #111111 !important; }
    .stProgress > div > div > div > div { background: #FFD700 !important; }
    .stCaption, .stMarkdown p { color: #e0e0ff !important; }


    /* TABS - ALWAYS VISIBLE, BRIGHT */
    [data-testid="stTabs"] { background: #ffffff !important; border-radius: 16px !important; padding: 10px !important; border: 3px solid #667eea !important; margin: 15px 0 !important; }
    [data-testid="stTabs"] button, .stTabs [data-baseweb="tab"] { background: #E8E8FF !important; color: #111111 !important; border-radius: 12px !important; padding: 14px 22px !important; font-size: 18px !important; font-weight: 800 !important; border: 2px solid #667eea !important; }
    [data-testid="stTabs"] button[aria-selected="true"], .stTabs [aria-selected="true"] { background: #667eea !important; color: #ffffff !important; border: 2px solid #FFD700 !important; }
    [data-testid="stTabs"] button p { color: inherit !important; font-size: 18px !important; font-weight: 800 !important; }

</style>

<!-- WATERMARK -->
<div class="watermark">ALGOR AI</div>
<div class="watermark2">ALGOR AI • ALGOR AI • ALGOR AI</div>
""", unsafe_allow_html=True)

# ===== CLICK SOUND - Plays a tiny click on every button / key press =====
components.html("""
<script>
function playClick() {
    try {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = 'sine';
        osc.frequency.value = 1200;
        gain.gain.setValueAtTime(0.08, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.08);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start();
        osc.stop(ctx.currentTime + 0.08);
    } catch(e) {}
}
function playKey() {
    try {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = 'triangle';
        osc.frequency.value = 800 + Math.random()*400;
        gain.gain.setValueAtTime(0.05, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.05);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start();
        osc.stop(ctx.currentTime + 0.05);
    } catch(e) {}
}
document.addEventListener('click', playClick);
document.addEventListener('keydown', playKey);
</script>
""", height=0)

FREE_CODE = "ALGOR123"  # Free friends code
PRO_CODE = "ALGOR-PRO-500"  # Pro code - give after payment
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

# LOGIN
if not st.session_state.logged_in:
    # LOGO - clean, no white card, no blank line above
    import os
    _c1,_c2,_c3 = st.columns([1,1.2,1])
    with _c2:
        if os.path.exists("logo.png"):
            st.image("logo.png", width=120)
        else:
            st.error("logo.png NOT FOUND - upload it next to app.py")
    try:
        st.markdown('<div class="title-wrap"><img class="logo-img" src="https://raw.githubusercontent.com/" style="display:none"></div>', unsafe_allow_html=True)
    except: pass
    st.markdown('<div class="title-wrap"><div class="animated-title">Algor AI</div><span class="pro-badge-anim">PRO</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Your Personal AI • Chat • Images • Live News</div>', unsafe_allow_html=True)
    st.markdown('<div class="login-box">', unsafe_allow_html=True)
    st.markdown("### 🔐 Login to Algor AI")
    name_input = st.text_input("Your Name", placeholder="e.g. Ahmed...")
    code_input = st.text_input("Access Code", type="password", placeholder="Free: ALGOR123 | Pro: Ask Algor")
    if st.button("🚀 Enter Algor AI", type="primary"):
        if not name_input:
            st.error("Please enter your name!")
        elif code_input == FREE_CODE:
            st.session_state.logged_in = True
            st.session_state.user_name = name_input.strip()
            st.session_state.user_plan = "free"
            st.session_state.messages = [{"role": "assistant", "content": f"Hey {name_input}! Welcome to Algor AI FREE plan 👊\n\nYou have {FREE_MSG_LIMIT} chats + {FREE_IMG_LIMIT} images today."}]
            st.rerun()
        elif code_input == PRO_CODE:
            st.session_state.logged_in = True
            st.session_state.user_name = name_input.strip()
            st.session_state.user_plan = "pro"
            st.session_state.messages = [{"role": "assistant", "content": f"Hey {name_input}! Welcome to Algor AI PRO 👑 Unlimited chats + images!"}]
            st.rerun()
        else:
            st.error("Wrong code! Ask Algor for Free or Pro code.")
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown('<div class="pro-box">', unsafe_allow_html=True)
    st.markdown(f"### 👑 Algor AI PRO - {PRO_PRICE}")
    st.markdown("✅ Unlimited Chats • ✅ Unlimited Images • ✅ Live News + Memory")
    st.markdown(f"**To get Pro:** Send {PRO_PRICE} on JazzCash / Easypaisa to **{JAZZCASH_NUMBER}**")
    
    st.markdown('<div class="footer">Made with ❤️ by <b>Algor</b> • Algor AI © 2026</div>', unsafe_allow_html=True)
    st.stop()

# MAIN APP
api_key = os.environ.get("GROQ_API_KEY", "")
user_name = st.session_state.user_name
is_pro = st.session_state.user_plan == "pro"
memory = st.session_state.user_memory

if is_pro:
    try:
        st.markdown('<div class="title-wrap"><img class="logo-img" src="https://raw.githubusercontent.com/" style="display:none"></div>', unsafe_allow_html=True)
    except: pass
    st.markdown('<div class="title-wrap"><div class="animated-title">Algor AI</div><span class="pro-badge-anim">PRO</span></div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="title-wrap"><div class="animated-title">Algor AI</div></div>', unsafe_allow_html=True)

st.markdown(f'<div style="background:#ffffff; color:#111111; padding:12px 16px; border-radius:14px; text-align:center; font-size:16px; font-weight:700; border:2px solid #667eea;">Welcome back, {user_name} • {"👑 PRO - Unlimited chats + images" if is_pro else f"🆓 FREE - You have {FREE_MSG_LIMIT - st.session_state.msg_count} chats left today (used {st.session_state.msg_count}/{FREE_MSG_LIMIT})"}</div>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown(f"### 👋 Hi, {user_name}!")
    if is_pro:
        st.markdown('<div style="background:#FFD700; color:#111111; padding:14px; border-radius:12px; text-align:center; font-size:18px; font-weight:900;">👑 PRO PLAN - Unlimited ✅</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div style="background:#ffffff; color:#111111; padding:16px; border-radius:14px; border:3px solid #FFD700; text-align:center;"><div style="font-size:20px; font-weight:900; color:#111111;">🆓 FREE PLAN</div><div style="font-size:16px; font-weight:700; color:#111111; margin-top:6px;">You have {FREE_MSG_LIMIT - st.session_state.msg_count} chats left today</div><div style="font-size:15px; color:#333333; margin-top:4px;">Chats: {st.session_state.msg_count} / {FREE_MSG_LIMIT} used<br>Images: {st.session_state.img_count} / {FREE_IMG_LIMIT} used</div><div style="font-size:14px; color:#667eea; font-weight:700; margin-top:6px;">👑 Upgrade to Pro for Unlimited</div></div>', unsafe_allow_html=True)
        st.progress(st.session_state.msg_count / FREE_MSG_LIMIT)
        st.markdown(f"**Chats left:** {FREE_MSG_LIMIT - st.session_state.msg_count} / {FREE_MSG_LIMIT}")
        st.markdown(f"**Images left:** {FREE_IMG_LIMIT - st.session_state.img_count} / {FREE_IMG_LIMIT}")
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
    st.markdown(f"### 👑 Upgrade to Algor AI PRO - {PRO_PRICE}")
    st.markdown(f"Send {PRO_PRICE} on JazzCash / Easypaisa to **{JAZZCASH_NUMBER}**")
    if st.button("Close"):
        st.session_state.show_upgrade = False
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

memory_str = ""
if memory.get("likes"):
    memory_str += f"\nUser {user_name} likes: {memory['likes']}."
if memory.get("notes"):
    memory_str += f"\nRemember about {user_name}: {memory['notes']}."

SYSTEM_PROMPT = f"""You are Algor AI, friendly general assistant. Talking to {user_name}. {memory_str} Talk about ANYTHING. NEVER output code unless user EXPLICITLY says 'give me code', 'make website', 'make app'. If hi/hello/salam, reply warmly 1-2 lines using name. Keep short, friendly. Use Urdu/English mix if user uses Urdu. If LIVE INFO provided, use it."""


# ===== IMAGE STUDIO CLEAR - ONLY THIS SECTION =====
st.markdown("""
<style>
    .img-studio-card { background: #ffffff !important; color: #111111 !important; border-radius: 16px !important; padding: 18px !important; border: 2px solid #667eea !important; }
    .img-studio-card p, .img-studio-card div, .img-studio-card span, .img-studio-card label { color: #111111 !important; }
    .img-studio-card h3 { color: #111111 !important; }
    .img-title { background: #667eea !important; color: #ffffff !important; padding: 12px 16px !important; border-radius: 12px !important; text-align: center !important; font-size: 20px !important; font-weight: 800 !important; }
    .img-hint { background: #FFF3CD !important; color: #111111 !important; padding: 10px 14px !important; border-radius: 10px !important; border: 2px solid #FFD700 !important; font-weight: 600 !important; font-size: 15px !important; }
    .img-hint b { color: #111111 !important; }
</style>
""", unsafe_allow_html=True)


# FALLBACK - If tabs are hard to see, show big buttons too
_tc1, _tc2 = st.columns(2)
with _tc1:
    if st.button("💬  Go to Chat", use_container_width=True):
        st.session_state.active_tab = "chat"
with _tc2:
    if st.button("🎨  Go to Image Studio", use_container_width=True):
        st.session_state.active_tab = "image"
st.markdown('<div style="text-align:center; color:#ffffff; font-size:14px; font-weight:700;">👆 Tap above to switch - Chat or Image Studio</div>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["💬  Chat", "🎨  Image Studio"])

with tab1:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    if prompt := st.chat_input(f"Ask Algor AI anything, {user_name}..."):
        if not is_pro and st.session_state.msg_count >= FREE_MSG_LIMIT:
            st.warning(f"🆓 Free limit reached!")
            st.session_state.show_upgrade = True
            st.rerun()
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        clean = prompt.lower().strip()
        if clean in ["hi", "hi!", "hello", "hello!", "hey", "hey!", "salam", "salam!", "assalam o alaikum", "aoa", "hii", "hiii", "hi ali", "hello algor pakai"]:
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
    st.markdown('<div class="img-title">🎨 Image Studio - Make Any Image</div>', unsafe_allow_html=True)
    st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)
    if not is_pro:
        st.markdown(f'<div class="free-badge">🆓 FREE - Images: You have {FREE_IMG_LIMIT - st.session_state.img_count} left today (used {st.session_state.img_count} / {FREE_IMG_LIMIT})</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="pro-badge-big">👑 PRO - Unlimited Images ✅</div>', unsafe_allow_html=True)
    st.markdown('<div class="img-studio-card">', unsafe_allow_html=True)
    st.markdown("### ✏️ 1. Describe your image")
    st.markdown("Type in the white box below - e.g. *a cute cat wearing sunglasses in Karachi*")
    img_prompt = st.text_input("Describe image", placeholder="e.g. a cute cat wearing sunglasses in Karachi...", label_visibility="collapsed")
    st.markdown("### 🎨 2. Choose a style")
    style = st.selectbox("Style", ["Realistic Photo", "Cartoon / Anime", "Cinematic", "3D Pixar Style", "Painting"], label_visibility="collapsed")
    st.markdown('<div class="img-hint">👉 <b>Step 3:</b> Press the <b>✨ Generate Image</b> button below. Wait 10-20 seconds. Your image will appear below.</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    if st.button("✨ Generate Image"):
        if not is_pro and st.session_state.img_count >= FREE_IMG_LIMIT:
            st.warning("🆓 Free image limit reached! Upgrade to Pro for unlimited images.")
            st.session_state.show_upgrade = True
            st.rerun()
        if not img_prompt:
            st.warning("⚠️ Please type what image you want first in the white box above!")
        else:
            style_map = {"Realistic Photo": "realistic photo, highly detailed, 8k", "Cartoon / Anime": "cartoon anime style, colorful", "Cinematic": "cinematic, dramatic lighting, movie style", "3D Pixar Style": "3D pixar style, cute, high quality", "Painting": "beautiful oil painting, artistic"}
            full_prompt = f"{img_prompt}, {style_map[style]}"
            encoded = urllib.parse.quote(full_prompt)
            seed = random.randint(1, 999999)
            img_url = f"https://image.pollinations.ai/prompt/{encoded}?width=1024&height=1024&seed={seed}&nologo=true"
            with st.spinner("🎨 Algor AI is drawing your image... please wait 10-20 seconds..."):
                st.image(img_url, caption=f"Made by Algor AI for {user_name}: {img_prompt}")
                st.success("✅ Done! Your image is ready above. Try another one!")
                st.markdown(f"[⬇️ Click here to Download Image]({img_url})")
                if not is_pro:
                    st.session_state.img_count += 1

st.markdown('<div class="footer">Made with ❤️ by <b>Algor</b> • Algor AI PRO © 2026 • Private for Friends</div>', unsafe_allow_html=True)
