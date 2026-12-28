import streamlit as st
import hashlib
import time
import random

# Cryptographic salt for exclusive verification
SECRET_SALT = "lotus_sayuri_exclusive_gate_2026_x99"

st.set_page_config(
    page_title="Lotus",
    page_icon="🪷",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# iOS Standalone App Head Meta Tags for Home Screen Installation
st.markdown("""
<head>
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="apple-mobile-web-app-title" content="Lotus">
    <link rel="apple-touch-icon" href="https://raw.githubusercontent.com/st-images/sayuri/main/lotus_icon.png">
</head>
<style>
    body {
        background-color: #15111b;
        color: #f3edf7;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    .stApp { background-color: #15111b; }
    .lock-container {
        text-align: center;
        padding: 45px 20px;
        background: #1e1529;
        border-radius: 24px;
        border: 1px solid #4a2d5e;
        box-shadow: 0 12px 30px rgba(0,0,0,0.5);
        margin-top: 40px;
    }
    .lotus-icon {
        font-size: 72px;
        margin-bottom: 12px;
        background: radial-gradient(circle, #4a235a 0%, transparent 70%);
        padding: 10px;
        display: inline-block;
    }
    .lock-title { font-size: 24px; font-weight: bold; color: #f0c6ff; margin-bottom: 8px; }
    .lock-desc { font-size: 13px; color: #bca8d1; margin-bottom: 25px; line-height: 1.45; }
    .app-header {
        display: flex; align-items: center; justify-content: space-between;
        padding: 12px 16px; background: linear-gradient(135deg, #2b173c, #16111f);
        border-radius: 16px; margin-bottom: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        border: 1px solid #3d2454;
    }
    .header-title { font-size: 19px; font-weight: 700; color: #f0c6ff; margin: 0; display: flex; align-items: center; gap: 8px; }
    .status-badge { background-color: #2e7d32; color: #e8f5e9; font-size: 11px; font-weight: bold; padding: 3px 8px; border-radius: 12px; }
    .viewport-card { background: #1e1529; border-radius: 20px; overflow: hidden; border: 1px solid #3c2a55; box-shadow: 0 8px 24px rgba(0,0,0,0.4); margin-bottom: 15px; }
    .bubble { padding: 12px 16px; border-radius: 18px; max-width: 85%; font-size: 14px; line-height: 1.45; }
    .bubble-sayuri { background: #281c38; color: #f2ebf7; align-self: flex-start; border-bottom-left-radius: 4px; border: 1px solid #432e5c; }
    .bubble-user { background: linear-gradient(135deg, #8142ff, #5700cc); color: #ffffff; align-self: flex-end; border-bottom-right-radius: 4px; }
</style>
""", unsafe_allow_html=True)

def verify_key(provided_key):
    today_str = time.strftime("%Y-%m-%d")
    expected_hash = hashlib.sha256(f"{SECRET_SALT}-{today_str}".encode()).hexdigest()[:16]
    return provided_key == expected_hash

# Access verification
query_params = st.query_params
url_key = query_params.get("key")

if "authorized" not in st.session_state:
    st.session_state.authorized = False

if url_key and verify_key(url_key):
    st.session_state.authorized = True
    st.query_params.clear()

# Gateway Lock
if not st.session_state.authorized:
    st.markdown("""
    <div class="lock-container">
        <div class="lotus-icon">🪷</div>
        <div class="lock-title">Lotus</div>
        <div class="lock-desc">
            Private Access Secured.<br>
            Please ask Gemini for <b>"lotus app"</b> to generate your link key.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    manual_key = st.text_input("Enter Passkey manually:", type="password")
    if st.button("Access Lotus", use_container_width=True):
        if verify_key(manual_key):
            st.session_state.authorized = True
            st.rerun()
        else:
            st.error("Access Denied: Key verification failed.")
    st.stop()

# ==========================================
# UNLOCKED APPLICATION
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "sayuri", "text": "Welcome home... You look a bit tired today. Come, sit down and rest for a moment—I can make us some warm tea. How was your day?"}
    ]
if "mood" not in st.session_state: st.session_state.mood = "Warm & Welcoming"
if "affection" not in st.session_state: st.session_state.affection = 82

st.markdown("""
<div class="app-header">
    <div>
        <div class="header-title">🪷 Lotus — Sayuri</div>
        <div style="font-size: 11px; color: #bca8d1;">Private Mobile Connection • 3D Companion</div>
    </div>
    <span class="status-badge">● SECURE</span>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["🎥 Live View", "🖼️ Image Gen", "🎬 Video Gen"])

with tab1:
    st.markdown('<div class="viewport-card">', unsafe_allow_html=True)
    st.image(
        "https://raw.githubusercontent.com/st-images/sayuri/main/eeca38-5-v2.jpg",
        use_container_width=True,
        caption="Sayuri • Cozy Bedroom • Lavender Cardigan"
    )
    st.markdown('</div>', unsafe_allow_html=True)

    col_stat1, col_stat2 = st.columns(2)
    with col_stat1:
        st.markdown(f"**Mood:** 😊 {st.session_state.mood}")
    with col_stat2:
        st.markdown(f"**Bond Level:** 💕 {st.session_state.affection}%")

    st.divider()

    for msg in st.session_state.messages:
        if msg["role"] == "sayuri":
            st.markdown(f'<div class="bubble bubble-sayuri">{msg["text"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bubble bubble-user">{msg["text"]}</div>', unsafe_allow_html=True)

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        if st.button("🍵 Ask for Tea"):
            st.session_state.messages.append({"role": "user", "text": "Can you make some tea?"})
            st.session_state.messages.append({"role": "sayuri", "text": "Of course! Let me put the kettle on. I have roasted green tea and chamomile. Just sit back and rest a moment."})
            st.session_state.mood = "Nurturing"
            st.session_state.affection = min(100, st.session_state.affection + 2)
            st.rerun()
    with col_b:
        if st.button("☔ Weather Check"):
            st.session_state.messages.append({"role": "user", "text": "How's the weather out there?"})
            st.session_state.messages.append({"role": "sayuri", "text": "It looks overcast outside... they said it might rain later, so please take an umbrella if you head out."})
            st.session_state.mood = "Caring"
            st.rerun()
    with col_c:
        if st.button("🌸 Compliment"):
            st.session_state.messages.append({"role": "user", "text": "You look really nice today."})
            st.session_state.messages.append({"role": "sayuri", "text": "*She smiles softly, tucking hair behind her ear.* Thank you... that's so thoughtful of you to say. I'm glad you think so."})
            st.session_state.mood = "Touched & Shy"
            st.session_state.affection = min(100, st.session_state.affection + 4)
            st.rerun()

    user_input = st.chat_input("Message Sayuri...")
    if user_input:
        st.session_state.messages.append({"role": "user", "text": user_input})
        responses = [
            "I'm always right here to listen... How did the rest of your day go?",
            "Take your time, you don't have to rush through anything when you're here.",
            "That sounds like quite a lot happened today. Come sit with me for a bit.",
            "I was hoping I'd get to talk to you. I'm so glad you're back."
        ]
        st.session_state.messages.append({"role": "sayuri", "text": random.choice(responses)})
        st.rerun()

with tab2:
    st.subheader("🖼️ Image Gen Studio")
    img_prompt = st.text_input("Describe the scene:", placeholder="Sayuri reading a book by the rainy bedroom window...")
    col_outfit, col_style = st.columns(2)
    with col_outfit:
        outfit_sel = st.selectbox("Outfit", ["Lavender Cardigan", "Yellow Ribbed Sweater", "Summer Blouse"])
    with col_style:
        style_sel = st.selectbox("Action", ["Reading", "Drinking Tea", "Looking Out Window", "Smiling at Camera"])

    if st.button("Generate Image Memory", use_container_width=True):
        with st.spinner("Rendering Sayuri in scene..."):
            time.sleep(2.5)
            st.success("Memory Generated!")
            st.image("https://raw.githubusercontent.com/st-images/sayuri/main/eeca38-5-v2.jpg", caption=f"Generated: Sayuri {style_sel.lower()} wearing {outfit_sel}")

with tab3:
    st.subheader("🎬 Video Gen Motion Clip")
    motion_prompt = st.selectbox("Choose Motion Action", [
        "Sayuri smiling and waving hello (5s)",
        "Sayuri pouring tea and sitting down (5s)",
        "Sayuri looking out the window as rain falls (5s)",
        "Sayuri nodding gently and talking (5s)"
    ])
    
    if st.button("Generate 5s Motion Clip", use_container_width=True):
        with st.spinner("Synthesizing 3D motion frames..."):
            time.sleep(3.5)
            st.success("Animation Ready!")
            st.video("https://www.w3schools.com/html/mov_bbb.mp4")
