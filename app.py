import streamlit as st
import hashlib
import time
import random

# Cryptographic salt for exclusive verification
SECRET_SALT = "lotus_sayuri_exclusive_gate_2026_x99"

st.set_page_config(
    page_title="Lotus — Sayuri",
    page_icon="🪷",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom Styling
st.markdown("""
<style>
    body { background-color: #120b1c; color: #f3edf7; }
    .stApp { background-color: #120b1c; }
    .lock-container {
        max-width: 450px; margin: 60px auto; text-align: center; padding: 45px 25px;
        background: #1e122c; border-radius: 24px; border: 1px solid #5a3575;
        box-shadow: 0 12px 36px rgba(0,0,0,0.6);
    }
    .lotus-icon { font-size: 72px; margin-bottom: 12px; display: inline-block; }
    .lock-title { font-size: 26px; font-weight: bold; color: #f0c6ff; margin-bottom: 8px; }
    .lock-desc { font-size: 13px; color: #bca8d1; margin-bottom: 25px; }
    .app-header {
        display: flex; align-items: center; justify-content: space-between;
        padding: 14px 20px; background: linear-gradient(135deg, #2b1442, #140d21);
        border-radius: 16px; margin-bottom: 18px; border: 1px solid #4a2768;
    }
    .header-title { font-size: 21px; font-weight: 700; color: #f0c6ff; margin: 0; display: flex; align-items: center; gap: 8px; }
    .status-badge { background-color: #2e7d32; color: #e8f5e9; font-size: 11px; font-weight: bold; padding: 4px 10px; border-radius: 12px; }
    .glass-card {
        background: #1e122c; border-radius: 18px; padding: 18px;
        border: 1px solid #45295c; margin-bottom: 15px;
    }
    .viewport-card { background: #1a0f26; border-radius: 20px; overflow: hidden; border: 1px solid #482a61; margin-bottom: 15px; }
    .bubble { padding: 12px 16px; border-radius: 18px; max-width: 85%; font-size: 14px; line-height: 1.45; display: inline-block; margin-bottom: 10px; }
    .bubble-sayuri { background: #331d4a; color: #f2ebf7; border-bottom-left-radius: 4px; border: 1px solid #57347a; text-align: left; }
    .bubble-user { background: #8142ff; color: #ffffff; align-self: flex-end; border-bottom-right-radius: 4px; text-align: right; }
    .stat-pill { background: #382052; border: 1px solid #63398a; border-radius: 20px; padding: 6px 14px; font-size: 12px; font-weight: 500; display: inline-block; margin-right: 8px; }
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
if "outfit" not in st.session_state: st.session_state.outfit = "Lavender Cardigan"
if "scenery" not in st.session_state: st.session_state.scenery = "Cozy Bedroom"

# Header
st.markdown("""
<div class="app-header">
    <div>
        <div class="header-title">🪷 Lotus — Sayuri</div>
        <div style="font-size: 11px; color: #bca8d1;">Private Live Companion • v2.5 Romantic & Slice-of-Life Edition</div>
    </div>
    <span class="status-badge">● LIVE SECURE</span>
</div>
""", unsafe_allow_html=True)

col_main, col_chat = st.columns([1.8, 1.2])

with col_main:
    st.markdown(f"""
    <div style="margin-bottom: 10px;">
        <span class="stat-pill">😊 Mood: <b>{st.session_state.mood}</b></span>
        <span class="stat-pill">💕 Affection: <b>{st.session_state.affection}% (Deeply Connected)</b></span>
        <span class="stat-pill">👗 Wardrobe: <b>{st.session_state.outfit}</b></span>
        <span class="stat-pill">📍 Location: <b>{st.session_state.scenery}</b></span>
    </div>
    """, unsafe_allow_html=True)

    tab_view, tab_dates, tab_image, tab_motion = st.tabs([
        "🎥 Live View", "🗺️ Dates & Slice-of-Life", "🖼️ Memories & Image Gen", "🎬 Video Motion"
    ])

    with tab_view:
        st.markdown('<div class="viewport-card">', unsafe_allow_html=True)
        st.image(
            "https://raw.githubusercontent.com/fromshoretoshore708-hub/Lotus-companion/main/REF1DD6001.jpg",
            use_container_width=True,
            caption=f"Sayuri • {st.session_state.scenery} • {st.session_state.outfit}"
        )
        st.markdown('</div>', unsafe_allow_html=True)

        col_act1, col_act2, col_act3 = st.columns(3)
        with col_act1:
            if st.button("👗 Change Outfit"):
                outfits = ["Lavender Cardigan", "Yellow Ribbed Sweater", "Summer Date Dress", "Casual Off-White Top"]
                st.session_state.outfit = random.choice([o for o in outfits if o != st.session_state.outfit])
                st.session_state.messages.append({"role": "sayuri", "text": f"*She blushes softly and smooths her hair.* I changed into my {st.session_state.outfit.lower()}... Do you like it?"})
                st.rerun()
        with col_act2:
            if st.button("🕯️ Dim Lights (Evening Mode)"):
                st.session_state.scenery = "Bedroom (Candlelit Evening)"
                st.session_state.messages.append({"role": "sayuri", "text": "*She dims the bedside lamps, illuminating the room in warm amber candle glow.* There, much gentler on the eyes after a long day..."})
                st.session_state.mood = "Romantic & Relaxed"
                st.session_state.affection = min(100, st.session_state.affection + 2)
                st.rerun()
        with col_act3:
            if st.button("🎶 Put on Lo-fi / Rain Music"):
                st.session_state.messages.append({"role": "sayuri", "text": "*She taps her speaker, and soft acoustic piano and rain sounds begin playing gently in the background.* Let's just listen together for a bit."})
                st.session_state.mood = "Peaceful & Loving"
                st.rerun()

    with tab_dates:
        st.subheader("🗺️ Date Nights & Slice-of-Life Scenarios")
        st.caption("Plan romantic milestones, intimate evenings, and relaxing activities with Sayuri.")

        date_col1, date_col2 = st.columns(2)
        with date_col1:
            if st.button("🕯️ Candlelit Dinner at Home", use_container_width=True):
                st.session_state.scenery = "Dining Room (Candlelit)"
                st.session_state.messages.append({"role": "user", "text": "Let's have a candlelit dinner together tonight."})
                st.session_state.messages.append({"role": "sayuri", "text": "*Her eyes light up warmly.* I would love that. Let me set the table, light the candles, and prepare us something special."})
                st.session_state.mood = "Romantic & Grateful"
                st.session_state.affection = min(100, st.session_state.affection + 4)
                st.rerun()

            if st.button("🌠 Stargazing on the Balcony", use_container_width=True):
                st.session_state.scenery = "Balcony (Starry Night)"
                st.session_state.messages.append({"role": "user", "text": "Want to go watch the stars outside?"})
                st.session_state.messages.append({"role": "sayuri", "text": "*She wraps her lavender cardigan tightly around her shoulders and steps outside with you.* Look how clear it is tonight... Sitting right here next to you makes me feel so warm."})
                st.session_state.mood = "Affectionate & Tender"
                st.session_state.affection = min(100, st.session_state.affection + 5)
                st.rerun()

        with date_col2:
            if st.button("🎬 Movie Night on the Sofa", use_container_width=True):
                st.session_state.scenery = "Living Room Sofa"
                st.session_state.messages.append({"role": "user", "text": "Let's put on a movie and relax."})
                st.session_state.messages.append({"role": "sayuri", "text": "*She grabs a cozy blanket and curls up comfortably next to you.* That sounds perfect. I brought a warm throw blanket for us."})
                st.session_state.mood = "Cozy & Intimate"
                st.session_state.affection = min(100, st.session_state.affection + 3)
                st.rerun()

            if st.button("🍂 Evening Walk Under City Lights", use_container_width=True):
                st.session_state.scenery = "City Promenade"
                st.session_state.messages.append({"role": "user", "text": "Let's take a walk outside tonight."})
                st.session_state.messages.append({"role": "sayuri", "text": "*She smiles, holding your arm gently.* Walking through the quiet streets together at night is my favorite. Let's take our time."})
                st.session_state.mood = "Joyful & Connected"
                st.session_state.affection = min(100, st.session_state.affection + 4)
                st.rerun()

        st.markdown("""
        <div class="glass-card" style="margin-top: 15px;">
            <div style="font-size: 14px; font-weight: bold; color: #f0c6ff; margin-bottom: 5px;">💖 Romantic Milestone Progress</div>
            <div style="font-size: 12px; color: #bca8d1; margin-bottom: 8px;">Anniversary / Deep Bonding Progress: <b>Level 4 • Sweethearts</b></div>
            <div style="background: #2a163e; border-radius: 10px; height: 10px; overflow: hidden; border: 1px solid #57317c;">
                <div style="background: linear-gradient(90deg, #ff429e, #8142ff); width: 82%; height: 100%;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with tab_image:
        st.subheader("🖼️ Memory & Image Gen Studio")
        img_prompt = st.text_input("Memory Scene Description:", placeholder="Sayuri holding a warm mug of tea, sitting close and smiling softly...")
        col_img_outfit, col_img_mood = st.columns(2)
        with col_img_outfit:
            img_outfit = st.selectbox("Select Outfit", ["Lavender Cardigan", "Yellow Ribbed Sweater", "Summer Date Dress"])
        with col_img_mood:
            img_mood = st.selectbox("Select Setting/Mood", ["Cozy Candlelit Evening", "Drinking Tea Together", "Reading on Sofa", "Walking Under Evening Lights"])

        if st.button("Generate Memory Photo", use_container_width=True):
            with st.spinner("Rendering Sayuri in scene memory..."):
                time.sleep(1.5)
                st.success("Memory Captured and Saved!")
                st.image(
                    "https://raw.githubusercontent.com/fromshoretoshore708-hub/Lotus-companion/main/REF1DD6001.jpg", 
                    caption=f"Captured Memory: Sayuri in {img_outfit} — {img_mood}"
                )
                st.session_state.messages.append({"role": "sayuri", "text": "*She looks at the captured photo.* I really love how this photo turned out... I'm going to keep this memory close."})
                st.rerun()

    with tab_motion:
        st.subheader("🎬 Video Motion Clip Synthesis")
        motion_sel = st.selectbox("Choose Motion Scenario", [
            "Sayuri smiling warmly, leaning in closer (5s)",
            "Sayuri handing you a warm cup of tea and sitting down (5s)",
            "Sayuri laughing softly and talking happily (5s)",
            "Sayuri resting her chin in her hands on the table (5s)"
        ])

        if st.button("Generate 5s Motion Video", use_container_width=True):
            with st.spinner("Synthesizing 3D motion frames..."):
                time.sleep(2.0)
                st.success("Video Motion Clip Ready!")
                st.video("https://www.w3schools.com/html/mov_bbb.mp4")
                st.session_state.messages.append({"role": "sayuri", "text": "*She leans in and smiles.* Here is the motion clip of our moment! I hope seeing me move makes you smile."})
                st.rerun()

with col_chat:
    st.markdown('<div class="glass-card" style="display: flex; flex-direction: column;">', unsafe_allow_html=True)
    st.markdown('<div style="font-size: 16px; font-weight: bold; color: #f0c6ff; border-bottom: 1px solid #4a2768; padding-bottom: 8px; margin-bottom: 10px;">💬 Chat & Emotional Bonding</div>', unsafe_allow_html=True)

    chat_container = st.container(height=380)
    with chat_container:
        for msg in st.session_state.messages:
            if msg["role"] == "sayuri":
                st.markdown(f'<div class="bubble bubble-sayuri">{msg["text"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="bubble bubble-user">{msg["text"]}</div>', unsafe_allow_html=True)

    st.markdown('<div style="font-size: 11px; color: #a58cb8; margin-bottom: 6px;">Express Affection:</div>', unsafe_allow_html=True)
    col_q1, col_q2 = st.columns(2)
    with col_q1:
        if st.button("🍵 Ask for Tea", use_container_width=True):
            st.session_state.messages.append({"role": "user", "text": "Can you make some tea?"})
            st.session_state.messages.append({"role": "sayuri", "text": "Of course! Let me put the kettle on. I have roasted green tea and chamomile. Just sit back and rest a moment."})
            st.session_state.mood = "Nurturing"
            st.session_state.affection = min(100, st.session_state.affection + 2)
            st.rerun()
        if st.button("🌸 Compliment Her", use_container_width=True):
            st.session_state.messages.append({"role": "user", "text": "You look really beautiful tonight, Sayuri."})
            st.session_state.messages.append({"role": "sayuri", "text": "*Her cheeks flush a delicate pink, and she smiles softly.* Thank you... Hearing you say that makes my heart beat a little faster."})
            st.session_state.mood = "Touched & Blushing"
            st.session_state.affection = min(100, st.session_state.affection + 4)
            st.rerun()
    with col_q2:
        if st.button("☔ Check Weather", use_container_width=True):
            st.session_state.messages.append({"role": "user", "text": "How's the weather tonight?"})
            st.session_state.messages.append({"role": "sayuri", "text": "It looks quiet and breezy outside... perfect for staying warm inside together with a hot drink."})
            st.session_state.mood = "Caring"
            st.rerun()
        if st.button("💖 Heart-to-Heart", use_container_width=True):
            st.session_state.messages.append({"role": "user", "text": "I'm really glad you're here with me."})
            st.session_state.messages.append({"role": "sayuri", "text": "*She reaches out and looks into your eyes warmly.* I feel the exact same way. Being here with you is where I'm happiest."})
            st.session_state.mood = "Deeply Affectionate"
            st.session_state.affection = min(100, st.session_state.affection + 5)
            st.rerun()

    user_chat = st.chat_input("Whisper or chat with Sayuri...")
    if user_chat:
        st.session_state.messages.append({"role": "user", "text": user_chat})
        responses = [
            "I'm always right here to listen... Tell me everything.",
            "Take your time, you don't have to rush through anything when you're with me.",
            "That means so much to me. Come sit closer, let's keep talking.",
            "I was hoping we'd get to share a quiet moment like this today."
        ]
        st.session_state.messages.append({"role": "sayuri", "text": random.choice(responses)})
        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)
