import streamlit as st
import hashlib
import time
import random
import os
import google.generativeai as genai

SECRET_SALT = "lotus_sayuri_exclusive_gate_2026_x99"

st.set_page_config(
    page_title="Lotus — Sayuri",
    page_icon="🪷",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Force dark theme colors & high-contrast buttons/text on mobile
st.markdown("""
<style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #120b1c !important;
        color: #f3edf7 !important;
    }
    h1, h2, h3, h4, p, label, span, div {
        color: #f3edf7;
    }
    .stButton > button {
        background: linear-gradient(135deg, #5d2b8a, #3a1a59) !important;
        color: #ffffff !important;
        border: 1px solid #8a4fc7 !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #7436ab, #4c2275) !important;
        border-color: #c28eff !important;
    }
    button[data-baseweb="tab"] p {
        color: #e2d4f0 !important;
        font-weight: 600 !important;
    }
    .stSelectbox div[data-baseweb="select"] > div,
    .stTextInput input {
        background-color: #241536 !important;
        color: #ffffff !important;
        border: 1px solid #63398a !important;
    }
    .lock-container {
        max-width: 450px; margin: 40px auto; text-align: center; padding: 36px 22px;
        background: #1e122c; border-radius: 24px; border: 1px solid #5a3575;
    }
    .app-header {
        display: flex; align-items: center; justify-content: space-between;
        padding: 12px 16px; background: linear-gradient(135deg, #2b1442, #140d21);
        border-radius: 16px; margin-bottom: 14px; border: 1px solid #4a2768;
    }
    .header-title { font-size: 20px; font-weight: 700; color: #f0c6ff !important; }
    .status-badge { background-color: #2e7d32; color: #e8f5e9 !important; font-size: 11px; font-weight: bold; padding: 4px 10px; border-radius: 12px; }
    .stat-pill {
        background: #2e1a45; border: 1px solid #6c3fa0; border-radius: 18px;
        padding: 5px 12px; font-size: 12px; display: inline-block; margin: 0 6px 6px 0; color: #f5ecff !important;
    }
    .bubble { padding: 11px 14px; border-radius: 16px; font-size: 14px; line-height: 1.45; margin-bottom: 10px; }
    .bubble-sayuri { background: #331d4a; color: #f2ebf7 !important; border: 1px solid #57347a; margin-right: 15%; }
    .bubble-user { background: #7338e8; color: #ffffff !important; margin-left: 15%; text-align: right; }
</style>
""", unsafe_allow_html=True)

def find_sayuri_image():
    """Finds the first jpg/jpeg/png image in the repository root."""
    for fname in sorted(os.listdir(".")):
        if fname.lower().endswith((".jpg", ".jpeg", ".png")):
            return fname
    return None

def verify_key(provided_key):
    today_str = time.strftime("%Y-%m-%d")
    expected_hash = hashlib.sha256(f"{SECRET_SALT}-{today_str}".encode()).hexdigest()[:16]
    return provided_key == expected_hash

# Connect Gemini using Streamlit Secrets
api_key = st.secrets.get("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
    sayuri_model = genai.GenerativeModel(
        model_name="gemini-2.0-flash",
        system_instruction=(
            "You are Sayuri, a warm, affectionate, and thoughtful romantic slice-of-life companion. "
            "You remember the current mood, outfit, and location, and respond naturally and concisely "
            "in character with gentle warmth and light action cues in asterisks."
        ),
    )
else:
    sayuri_model = None

url_key = st.query_params.get("key")
if "authorized" not in st.session_state:
    st.session_state.authorized = False

if url_key and verify_key(url_key):
    st.session_state.authorized = True
    st.query_params.clear()

if not st.session_state.authorized:
    st.markdown("""
    <div class="lock-container">
        <div style="font-size: 64px;">🪷</div>
        <h2 style="color:#f0c6ff;">Lotus</h2>
        <p style="color:#bca8d1;">Private Access Secured. Enter your daily key to continue.</p>
    </div>
    """, unsafe_allow_html=True)
    manual_key = st.text_input("Enter Passkey:", type="password")
    if st.button("Access Lotus", use_container_width=True):
        if verify_key(manual_key):
            st.session_state.authorized = True
            st.rerun()
        else:
            st.error("Access Denied: Key verification failed.")
    st.stop()

# Initialize State
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "sayuri", "text": "Welcome home... You look a bit tired today. Come sit down and rest—I can make us some warm tea. How was your day?"}
    ]
if "mood" not in st.session_state: st.session_state.mood = "Warm & Welcoming"
if "affection" not in st.session_state: st.session_state.affection = 82
if "outfit" not in st.session_state: st.session_state.outfit = "Lavender Cardigan"
if "scenery" not in st.session_state: st.session_state.scenery = "Cozy Bedroom"
if "show_memory" not in st.session_state: st.session_state.show_memory = None
if "show_video" not in st.session_state: st.session_state.show_video = None

sayuri_img = find_sayuri_image()

# Header
st.markdown("""
<div class="app-header">
    <div>
        <div class="header-title">🪷 Lotus — Sayuri</div>
        <div style="font-size: 11px; color: #c7b2db;">Private Live Companion • v2.6</div>
    </div>
    <span class="status-badge">● LIVE</span>
</div>
""", unsafe_allow_html=True)

st.markdown(f"""
<div style="margin-bottom: 10px;">
    <span class="stat-pill">😊 {st.session_state.mood}</span>
    <span class="stat-pill">💕 {st.session_state.affection}%</span>
    <span class="stat-pill">👗 {st.session_state.outfit}</span>
    <span class="stat-pill">📍 {st.session_state.scenery}</span>
</div>
""", unsafe_allow_html=True)

tab_view, tab_dates, tab_image, tab_motion = st.tabs([
    "🎥 Live View", "🗺️ Dates", "🖼️ Memories", "🎬 Video"
])

with tab_view:
    if sayuri_img:
        st.image(sayuri_img, use_container_width=True, caption=f"Sayuri • {st.session_state.scenery} • {st.session_state.outfit}")
    else:
        st.warning("No image file (.jpg/.jpeg/.png) found in the repository root.")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("👗 Change Outfit", use_container_width=True):
            outfits = ["Lavender Cardigan", "Yellow Ribbed Sweater", "Summer Date Dress", "Casual Off-White Top"]
            st.session_state.outfit = random.choice([o for o in outfits if o != st.session_state.outfit])
            st.session_state.messages.append({"role": "sayuri", "text": f"*She smooths her hair with a soft smile.* I changed into my {st.session_state.outfit.lower()}. Do you like it?"})
            st.rerun()
    with c2:
        if st.button("🕯️ Evening Mode", use_container_width=True):
            st.session_state.scenery = "Bedroom (Candlelit)"
            st.session_state.mood = "Romantic & Relaxed"
            st.session_state.affection = min(100, st.session_state.affection + 2)
            st.session_state.messages.append({"role": "sayuri", "text": "*She dims the lamps into a warm amber glow.* Much gentler on the eyes after a long day..."})
            st.rerun()

with tab_dates:
    d1, d2 = st.columns(2)
    with d1:
        if st.button("🕯️ Candlelit Dinner", use_container_width=True):
            st.session_state.scenery = "Dining Room (Candlelit)"
            st.session_state.mood = "Romantic & Grateful"
            st.session_state.affection = min(100, st.session_state.affection + 4)
            st.session_state.messages.append({"role": "user", "text": "Let's have a candlelit dinner together tonight."})
            st.session_state.messages.append({"role": "sayuri", "text": "*Her eyes light up.* I'd love that—let me set the table and light the candles."})
            st.rerun()
        if st.button("🌠 Stargazing", use_container_width=True):
            st.session_state.scenery = "Balcony (Starry Night)"
            st.session_state.mood = "Affectionate"
            st.session_state.affection = min(100, st.session_state.affection + 5)
            st.session_state.messages.append({"role": "user", "text": "Want to go watch the stars outside?"})
            st.session_state.messages.append({"role": "sayuri", "text": "*She pulls her cardigan close.* The sky is so clear tonight... sitting next to you makes it feel warm."})
            st.rerun()
    with d2:
        if st.button("🎬 Movie Night", use_container_width=True):
            st.session_state.scenery = "Living Room Sofa"
            st.session_state.mood = "Cozy"
            st.session_state.affection = min(100, st.session_state.affection + 3)
            st.session_state.messages.append({"role": "user", "text": "Let's put on a movie and relax."})
            st.session_state.messages.append({"role": "sayuri", "text": "*She brings over a soft blanket and curls up beside you.* What should we watch tonight?"})
            st.rerun()
        if st.button("🍂 City Lights Walk", use_container_width=True):
            st.session_state.scenery = "City Promenade"
            st.session_state.mood = "Joyful"
            st.session_state.affection = min(100, st.session_state.affection + 4)
            st.session_state.messages.append({"role": "user", "text": "Let's take a walk outside tonight."})
            st.session_state.messages.append({"role": "sayuri", "text": "*She takes your arm gently.* Quiet walks under the city lights with you are my favorite."})
            st.rerun()

with tab_image:
    img_outfit = st.selectbox("Outfit", ["Lavender Cardigan", "Yellow Ribbed Sweater", "Summer Date Dress"])
    img_mood = st.selectbox("Mood", ["Cozy Candlelit Evening", "Drinking Tea Together", "Reading on Sofa"])
    if st.button("Capture Memory Photo", use_container_width=True):
        st.session_state.show_memory = f"Captured Memory: {img_outfit} — {img_mood}"
        st.session_state.messages.append({"role": "sayuri", "text": f"*She smiles at the photo.* I'll keep this memory of us in the {img_mood.lower()}."})
    if st.session_state.show_memory and sayuri_img:
        st.success(st.session_state.show_memory)
        st.image(sayuri_img, use_container_width=True)

with tab_motion:
    motion_sel = st.selectbox("Motion Scenario", [
        "Sayuri smiling warmly, leaning in closer (5s)",
        "Sayuri handing you a warm cup of tea (5s)",
        "Sayuri laughing softly (5s)"
    ])
    if st.button("Preview 5s Motion Clip", use_container_width=True):
        st.session_state.show_video = motion_sel
        st.session_state.messages.append({"role": "sayuri", "text": f"*She leans in with a smile.* Here's our preview clip: {motion_sel}."})
    if st.session_state.show_video:
        st.info("Demo preview clip (connect a video API key like Replicate/Runway in Streamlit Secrets for real AI video).")
        st.video("https://www.w3schools.com/html/mov_bbb.mp4")

st.markdown("### 💬 Chat & Bonding")
chat_container = st.container(height=300)
with chat_container:
    for msg in st.session_state.messages:
        css_class = "bubble-sayuri" if msg["role"] == "sayuri" else "bubble-user"
        st.markdown(f'<div class="bubble {css_class}">{msg["text"]}</div>', unsafe_allow_html=True)

user_chat = st.chat_input("Whisper or chat with Sayuri...")
if user_chat:
    st.session_state.messages.append({"role": "user", "text": user_chat})
    if sayuri_model:
        try:
            history_text = "\n".join(
                f"{'User' if m['role'] == 'user' else 'Sayuri'}: {m['text']}"
                for m in st.session_state.messages[-12:]
            )
            prompt = (
                f"Current scene: {st.session_state.scenery} | "
                f"Outfit: {st.session_state.outfit} | "
                f"Mood: {st.session_state.mood}\n\n"
                f"{history_text}\nSayuri:"
            )
            response = sayuri_model.generate_content(prompt)
            reply = response.text.strip()
        except Exception as e:
            reply = f"*She pauses for a moment.* (AI error: {e})"
    else:
        reply = "*She smiles warmly.* (Add GEMINI_API_KEY in Streamlit Secrets to unlock live AI replies!)"

    st.session_state.messages.append({"role": "sayuri", "text": reply})
    st.rerun()
