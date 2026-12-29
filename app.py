import base64
import json
import os
import streamlit as st

try:
    import google.generativeai as genai
except Exception:
    genai = None

MEMORY_FILE = "lotus_memory.json"
DEFAULT_PASSKEY = "lotus-sayuri-2026"
OUTFITS = [
    "Lavender Cardigan",
    "Yellow Ribbed Sweater",
    "Summer Date Dress",
    "Casual Off-White Top",
]
SCENES = [
    "3D Room",
    "Candlelit Room",
    "Dining Room (Candlelit)",
    "Balcony (Starry Night)",
    "Living Room Sofa",
    "City Promenade",
]
EXPRESSIONS = [
    "Warm Smile",
    "Soft Gaze",
    "Playful Blush",
    "Thoughtful",
    "Sleepy & Cozy",
]

st.set_page_config(
    page_title="Lotus — Sayuri",
    page_icon="🪷",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
    :root {
        --bg: #12091c;
        --panel: #211233;
        --panel-2: #2d1845;
        --border: rgba(188, 134, 255, 0.28);
        --text: #f7f1ff;
        --muted: #c5b1de;
        --bubble-user: #7c4dff;
        --bubble-ai: #321b4c;
    }

    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"] {
        background: radial-gradient(circle at 50% 0%, #2a1342 0%, var(--bg) 65%) !important;
        color: var(--text) !important;
        max-width: 100vw !important;
        overflow-x: hidden !important;
    }

    .block-container {
        width: 100% !important;
        max-width: 430px !important;
        padding-top: 0.65rem !important;
        padding-bottom: calc(6.2rem + env(safe-area-inset-bottom)) !important;
        padding-left: 0.65rem !important;
        padding-right: 0.65rem !important;
        overflow-x: hidden !important;
    }

    /* Top app bar */
    .top-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 9px 12px;
        margin-bottom: 8px;
    }
    .brand-group {
        display: flex;
        align-items: center;
        gap: 6px;
        font-weight: 700;
        font-size: 14.5px;
        color: #f8eaff;
        min-width: 0;
        white-space: nowrap;
    }
    .bond-chip {
        background: rgba(168, 85, 247, 0.25);
        border: 1px solid rgba(216, 180, 254, 0.45);
        color: #f5e8ff;
        border-radius: 999px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 700;
    }
    .icon-row {
        display: flex;
        gap: 5px;
        color: var(--muted);
        font-size: 13px;
        flex-shrink: 0;
    }

    /* Live View frame */
    .live-frame {
        position: relative;
        width: 100%;
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid var(--border);
        background: #180c26;
        margin-bottom: 8px;
    }
    .live-frame img {
        width: 100%;
        height: 230px;
        object-fit: cover;
        object-position: center 20%;
        display: block;
    }
    .live-badge {
        position: absolute;
        top: 8px;
        left: 8px;
        background: rgba(220, 38, 38, 0.92);
        color: #ffffff;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.03em;
        padding: 3px 9px;
        border-radius: 999px;
        max-width: calc(100% - 16px);
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }
    .live-meta {
        position: absolute;
        bottom: 8px;
        left: 8px;
        right: 8px;
        background: rgba(18, 9, 28, 0.82);
        backdrop-filter: blur(6px);
        border-radius: 10px;
        padding: 5px 9px;
        font-size: 11px;
        color: #efe4ff;
        display: flex;
        justify-content: space-between;
        gap: 8px;
    }
    .live-meta span {
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }

    /* Compact buttons */
    .stButton {
        width: 100% !important;
        min-width: 0 !important;
    }
    .stButton > button {
        width: 100% !important;
        min-width: 0 !important;
        min-height: 36px !important;
        padding: 0.3rem 0.35rem !important;
        border-radius: 11px !important;
        background: linear-gradient(145deg, #4f277d, #2d1649) !important;
        color: #ffffff !important;
        border: 1px solid rgba(206, 162, 255, 0.35) !important;
        font-size: 11.5px !important;
        font-weight: 600 !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
    }
    .stButton > button:hover {
        border-color: #e2b8ff !important;
    }

    /* Safe horizontal rows without horizontal blowout */
    [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: wrap !important;
        gap: 6px !important;
        width: 100% !important;
        max-width: 100% !important;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="column"] {
        flex: 1 1 0 !important;
        min-width: 0 !important;
        width: auto !important;
    }

    /* Horizontal date cards */
    .date-strip {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 5px;
        margin: 8px 0 6px;
        width: 100%;
    }
    .date-card {
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 11px;
        padding: 7px 3px;
        text-align: center;
        font-size: 10px;
        line-height: 1.2;
        color: #f3e8ff;
        min-width: 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }
    .date-card .emoji {
        font-size: 15px;
        display: block;
        margin-bottom: 2px;
    }

    /* Chat bubbles */
    .msg-row {
        display: flex;
        align-items: flex-end;
        gap: 7px;
        margin-bottom: 8px;
        width: 100%;
        min-width: 0;
    }
    .msg-row.user {
        justify-content: flex-end;
    }
    .avatar-dot {
        width: 26px;
        height: 26px;
        border-radius: 50%;
        object-fit: cover;
        border: 1px solid rgba(216, 180, 254, 0.6);
        flex-shrink: 0;
    }
    .avatar-fallback {
        width: 26px;
        height: 26px;
        border-radius: 50%;
        background: #5b2b8c;
        color: #fff;
        font-size: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .bubble-ai {
        background: var(--bubble-ai);
        border: 1px solid rgba(196, 146, 255, 0.25);
        color: #f8f2ff;
        border-radius: 15px 15px 15px 4px;
        padding: 9px 12px;
        font-size: 13px;
        line-height: 1.4;
        max-width: 82%;
        min-width: 0;
        overflow-wrap: anywhere;
    }
    .bubble-user {
        background: linear-gradient(135deg, #8b5cf6, #6d28d9);
        color: #ffffff;
        border-radius: 15px 15px 4px 15px;
        padding: 9px 12px;
        font-size: 13px;
        line-height: 1.4;
        max-width: 82%;
        min-width: 0;
        overflow-wrap: anywhere;
    }

    /* Tabs compact on mobile */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px !important;
        overflow-x: auto !important;
    }
    .stTabs [data-baseweb="tab"] {
        font-size: 11.5px !important;
        padding: 6px 8px !important;
        white-space: nowrap !important;
    }

    /* Fix invisible text in iOS Safari chat input */
    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div,
    .stChatInputContainer,
    .stChatInputContainer > div {
        background-color: #1d0f2d !important;
        border-color: rgba(196, 146, 255, 0.45) !important;
        padding-bottom: env(safe-area-inset-bottom) !important;
    }
    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] input,
    .stSelectbox div[data-baseweb="select"] > div,
    .stTextInput input {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        caret-color: #f0c6ff !important;
        background-color: #1d0f2d !important;
        font-size: 16px !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #bda8d8 !important;
        -webkit-text-fill-color: #bda8d8 !important;
        opacity: 1 !important;
    }

    /* Remove white/light blocky footer strip around st.chat_input */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"],
    .stChatFloatingInputContainer,
    .stChatFloatingInputContainer > div {
        background: #12091c !important;
        background-color: #12091c !important;
        border-top: 1px solid rgba(188, 134, 255, 0.22) !important;
        box-shadow: none !important;
    }

    /* Hide Streamlit Cloud floating badges */
    [data-testid="stDecoration"],
    .viewerBadge_container__r5tak,
    ._profileContainer_gzau3_53,
    ._container_gzau3_1 {
        display: none !important;
    }

    .lock-card {
        padding: 28px 20px;
        border-radius: 22px;
        text-align: center;
        background: var(--panel);
        border: 1px solid var(--border);
        margin-top: 28px;
    }
</style>
""",
    unsafe_allow_html=True,
)


def load_memory() -> dict:
    default = {
        "affection": 94,
        "topics": {},
        "favorite_dates": {},
        "favorite_outfits": {},
        "notes": [],
        "turns": 0,
    }
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                default.update(data)
        except Exception:
            pass
    return default


def save_memory(mem: dict) -> None:
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(mem, f, indent=2)
    except Exception:
        pass


def update_learned_memory(mem: dict, user_text: str, outfit: str, scenery: str | None = None) -> None:
    mem["turns"] = mem.get("turns", 0) + 1
    mem["affection"] = min(100, mem.get("affection", 94) + 1)
    mem["favorite_outfits"][outfit] = mem["favorite_outfits"].get(outfit, 0) + 1
    if scenery:
        mem["favorite_dates"][scenery] = mem["favorite_dates"].get(scenery, 0) + 1

    keywords = [
        "tea", "coffee", "music", "games", "sleep", "tired", "work",
        "rain", "stars", "dinner", "movie", "books", "coding", "walk",
    ]
    lower = user_text.lower()
    for kw in keywords:
        if kw in lower:
            mem["topics"][kw] = mem["topics"].get(kw, 0) + 1

    if len(user_text) >= 12:
        notes = mem.get("notes", [])
        notes.append(user_text[:120])
        mem["notes"] = notes[-8:]
    save_memory(mem)


def build_memory_summary(mem: dict) -> str:
    top_topics = ", ".join(
        k for k, _ in sorted(mem.get("topics", {}).items(), key=lambda x: -x[1])[:4]
    ) or "general life"
    top_date = next(iter(sorted(mem.get("favorite_dates", {}).items(), key=lambda x: -x[1])), ("none", 0))[0]
    top_outfit = next(iter(sorted(mem.get("favorite_outfits", {}).items(), key=lambda x: -x[1])), ("Lavender Cardigan", 0))[0]
    recent_notes = " | ".join(mem.get("notes", [])[-3:]) or "none yet"
    return (
        f"Bond={mem.get('affection', 94)}%, Turns={mem.get('turns', 0)}, "
        f"TopTopics={top_topics}, FavDate={top_date}, FavOutfit={top_outfit}, RecentNotes={recent_notes}"
    )


def expected_passkey() -> str:
    return str(st.secrets.get("LOTUS_PASSKEY", DEFAULT_PASSKEY))


def verify_key(provided_key: str) -> bool:
    return provided_key.strip() == expected_passkey()


def pick_image_for_state(expression: str, outfit: str, scenery: str) -> str | None:
    files = [f for f in sorted(os.listdir(".")) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
    if not files:
        return None
    slugs = [
        expression.lower().replace(" ", "_"),
        outfit.lower().replace(" ", "_"),
        scenery.lower().replace(" ", "_"),
    ]
    for slug in slugs:
        for f in files:
            if slug in f.lower():
                return f
    return files[0]


def image_to_data_uri(path_or_bytes) -> str | None:
    if path_or_bytes is None:
        return None
    if isinstance(path_or_bytes, (bytes, bytearray)):
        b64 = base64.b64encode(bytes(path_or_bytes)).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    if os.path.exists(path_or_bytes):
        ext = os.path.splitext(path_or_bytes)[1].lower()
        mime = "image/png" if ext == ".png" else "image/jpeg"
        with open(path_or_bytes, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        return f"data:{mime};base64,{b64}"
    return None


def offline_smart_reply(user_text: str, state: dict, mem: dict) -> str:
    top_topics = sorted(mem.get("topics", {}).items(), key=lambda x: -x[1])
    topic_hint = f" (I remember you often bring up {top_topics[0][0]}.)" if top_topics else ""
    lower = user_text.lower()
    if any(w in lower for w in ("tired", "exhausted", "sleep", "long day")):
        return f"*She softens her expression to {state['expression'].lower()} and shifts closer in the {state['scenery'].lower()}.* Rest your eyes for a bit{topic_hint}—you don't have to carry everything at once."
    if any(w in lower for w in ("love", "miss", "close", "hug")):
        return f"*She smiles warmly in her {state['outfit'].lower()}.* I'm right here with you—our bond feels even steadier after {mem.get('turns', 1)} chats together."
    return (
        f"*She reacts with a {state['expression'].lower()} look in her {state['outfit'].lower()}.* "
        f"In the {state['scenery'].lower()}, I keep thinking about what you said: \"{user_text[:70]}\"{topic_hint}"
    )


# Auth gate
url_key = st.query_params.get("key")
st.session_state.setdefault("authorized", False)
if url_key and verify_key(url_key):
    st.session_state.authorized = True
    st.query_params.clear()

if not st.session_state.authorized:
    st.markdown(
        '<div class="lock-card"><div style="font-size:52px;">🪷</div>'
        '<h2 style="color:#f6dcff;margin:6px 0;">Lotus</h2>'
        '<p style="color:#c8b6de;">Enter your passkey to unlock Sayuri.</p></div>',
        unsafe_allow_html=True,
    )
    key_input = st.text_input("Passkey", type="password")
    if st.button("Unlock", use_container_width=True):
        if verify_key(key_input):
            st.session_state.authorized = True
            st.rerun()
        else:
            st.error("Invalid passkey.")
    st.stop()

# State & memory
mem = load_memory()
st.session_state.setdefault("outfit", "Lavender Cardigan")
st.session_state.setdefault("scenery", "3D Room")
st.session_state.setdefault("expression", "Warm Smile")
st.session_state.setdefault("generated_img_bytes", None)
st.session_state.setdefault("generated_caption", "")
st.session_state.setdefault("video_notice", None)
st.session_state.setdefault("memory_snapshot", None)
st.session_state.setdefault(
    "messages",
    [
        {"role": "user", "text": "I had a really long day, but being here with you makes everything better."},
        {"role": "sayuri", "text": "I'm so glad you're home... Sit with me, I poured us some warm tea. You don't have to carry it all alone."},
    ],
)

api_key = st.secrets.get("GEMINI_API_KEY")
chat_model_name = st.secrets.get("GEMINI_CHAT_MODEL", "gemini-3.8-flash")
image_model_name = st.secrets.get("GEMINI_IMAGE_MODEL", "")
video_clip_url = st.secrets.get("SAYURI_VIDEO_URL", "")

chat_model = None
if api_key and genai is not None:
    try:
        genai.configure(api_key=api_key)
        chat_model = genai.GenerativeModel(
            model_name=chat_model_name,
            system_instruction=(
                "You are Sayuri, a warm, grounded, affectionate companion. "
                "Keep replies concise, natural, and responsive to learned preferences."
            ),
        )
    except Exception:
        chat_model = None

# Top App Bar
st.markdown(
    f"""
    <div class="top-bar">
        <div class="brand-group">
            <span>🪷 Lotus — Sayuri</span>
            <span class="bond-chip">♥ {mem.get('affection', 94)}%</span>
        </div>
        <div class="icon-row">🔔 ⚙️ 👤</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Resolve active visual
active_img_source = (
    st.session_state.generated_img_bytes
    if st.session_state.generated_img_bytes is not None
    else pick_image_for_state(st.session_state.expression, st.session_state.outfit, st.session_state.scenery)
)
img_uri = image_to_data_uri(active_img_source)
avatar_uri = image_to_data_uri(pick_image_for_state("Warm Smile", "Lavender Cardigan", "3D Room"))

tab_live, tab_dates, tab_memories, tab_motion = st.tabs(
    ["Live", "Dates", "Memories", "Video"]
)

with tab_live:
    if img_uri:
        st.markdown(
            f"""
            <div class="live-frame">
                <div class="live-badge">● LIVE • {st.session_state.scenery.upper()}</div>
                <img src="{img_uri}" alt="Sayuri Live View" />
                <div class="live-meta">
                    <span>👗 {st.session_state.outfit}</span>
                    <span>😊 {st.session_state.expression}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.info("Upload a .jpg/.png photo to GitHub to display Sayuri.")

    a1, a2, a3 = st.columns(3)
    with a1:
        if st.button("Wardrobe", use_container_width=True):
            idx = (OUTFITS.index(st.session_state.outfit) + 1) % len(OUTFITS) if st.session_state.outfit in OUTFITS else 0
            st.session_state.outfit = OUTFITS[idx]
            st.session_state.generated_img_bytes = None
            update_learned_memory(mem, f"changed outfit to {st.session_state.outfit}", st.session_state.outfit)
            st.rerun()
    with a2:
        if st.button("Ambient", use_container_width=True):
            st.session_state.scenery = "Candlelit Room"
            st.session_state.expression = "Soft Gaze"
            st.session_state.generated_img_bytes = None
            st.rerun()
    with a3:
        if st.button("Evening", use_container_width=True):
            st.session_state.scenery = "Starry Balcony"
            st.session_state.expression = "Sleepy & Cozy"
            st.session_state.generated_img_bytes = None
            st.rerun()

    st.markdown(
        """
        <div class="date-strip">
            <div class="date-card"><span class="emoji">🕯️</span>Dinner</div>
            <div class="date-card"><span class="emoji">🌌</span>Stars</div>
            <div class="date-card"><span class="emoji">🎬</span>Movie</div>
            <div class="date-card"><span class="emoji">🌃</span>Walk</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    d1, d2, d3, d4 = st.columns(4)
    date_presets = [
        (d1, "Dinner", "Dining Room (Candlelit)", "Playful Blush"),
        (d2, "Stars", "Balcony (Starry Night)", "Soft Gaze"),
        (d3, "Movie", "Living Room Sofa", "Warm Smile"),
        (d4, "Walk", "City Promenade", "Thoughtful"),
    ]
    for col, label, scene, expr in date_presets:
        with col:
            if st.button(label, key=f"date_{label}", use_container_width=True):
                st.session_state.scenery = scene
                st.session_state.expression = expr
                st.session_state.generated_img_bytes = None
                update_learned_memory(mem, label.lower(), st.session_state.outfit, scene)
                st.rerun()

with tab_dates:
    st.selectbox("Outfit", OUTFITS, key="outfit")
    st.selectbox("Scene", SCENES, key="scenery")
    st.selectbox("Expression", EXPRESSIONS, key="expression")

with tab_memories:
    if st.session_state.memory_snapshot:
        st.success(st.session_state.memory_snapshot)
    st.code(build_memory_summary(mem), language="text")
    custom_prompt = st.text_input("Optional AI image detail", placeholder="e.g., holding warm tea by candlelight")
    if st.button("Generate AI Expression (Quota)", use_container_width=True):
        if not api_key or not image_model_name or genai is None:
            st.warning("Set GEMINI_IMAGE_MODEL in Streamlit Secrets to enable AI image generation.")
        else:
            try:
                ref_path = pick_image_for_state(st.session_state.expression, st.session_state.outfit, st.session_state.scenery)
                parts = [
                    f"Keep Sayuri's identity consistent. Expression: {st.session_state.expression}. "
                    f"Outfit: {st.session_state.outfit}. Scene: {st.session_state.scenery}. {custom_prompt}"
                ]
                if ref_path and os.path.exists(ref_path):
                    with open(ref_path, "rb") as f:
                        parts.append({"mime_type": "image/jpeg", "data": f.read()})
                resp = genai.GenerativeModel(image_model_name).generate_content(parts)
                saved = False
                for cand in getattr(resp, "candidates", []) or []:
                    for part in getattr(getattr(cand, "content", None), "parts", []) or []:
                        inline = getattr(part, "inline_data", None)
                        if inline and getattr(inline, "data", None):
                            st.session_state.generated_img_bytes = inline.data
                            st.session_state.generated_caption = f"{st.session_state.expression} • {st.session_state.outfit}"
                            saved = True
                            break
                if not saved:
                    st.info("No image bytes returned; keeping current photo.")
            except Exception as exc:
                st.error(f"Image error: {exc}")
    if st.button("Reset Local Memory", use_container_width=True):
        if os.path.exists(MEMORY_FILE):
            os.remove(MEMORY_FILE)
        st.rerun()

with tab_motion:
    if video_clip_url:
        st.video(video_clip_url)
    elif st.session_state.video_notice:
        st.info(st.session_state.video_notice)
    else:
        st.info("Set SAYURI_VIDEO_URL in Streamlit Secrets or tap '5s Clip' below.")

for m in st.session_state.messages[-8:]:
    if m["role"] == "user":
        st.markdown(
            f'<div class="msg-row user"><div class="bubble-user">{m["text"]}</div></div>',
            unsafe_allow_html=True,
        )
    else:
        av = (
            f'<img class="avatar-dot" src="{avatar_uri}" alt="Sayuri" />'
            if avatar_uri
            else '<div class="avatar-fallback">🪷</div>'
        )
        st.markdown(
            f'<div class="msg-row">{av}<div class="bubble-ai">{m["text"]}</div></div>',
            unsafe_allow_html=True,
        )

q1, q2 = st.columns(2)
with q1:
    if st.button("🎬 5s Clip", use_container_width=True):
        st.session_state.video_notice = f"Queued 5s clip: Sayuri in {st.session_state.scenery} ({st.session_state.expression})."
        st.rerun()
with q2:
    if st.button("📷 Save Memory", use_container_width=True):
        st.session_state.memory_snapshot = f"Saved: {st.session_state.scenery} • {st.session_state.outfit} ({st.session_state.expression})"
        update_learned_memory(mem, "captured memory", st.session_state.outfit, st.session_state.scenery)
        st.rerun()

prompt = st.chat_input("Whisper or chat with Sayuri...")
if prompt:
    st.session_state.messages.append({"role": "user", "text": prompt})
    update_learned_memory(mem, prompt, st.session_state.outfit, st.session_state.scenery)

    if chat_model:
        try:
            history = "\n".join(
                f"{'User' if x['role'] == 'user' else 'Sayuri'}: {x['text']}"
                for x in st.session_state.messages[-10:]
            )
            full_prompt = (
                f"[{build_memory_summary(mem)} | Expression={st.session_state.expression} | "
                f"Outfit={st.session_state.outfit} | Scene={st.session_state.scenery}]\n{history}\nSayuri:"
            )
            reply = chat_model.generate_content(full_prompt).text.strip()
        except Exception as exc:
            err = str(exc)
            if "429" in err or "quota" in err.lower() or "limit" in err.lower():
                reply = offline_smart_reply(prompt, st.session_state, mem)
            else:
                reply = f"*She pauses.* (AI error: {err})"
    else:
        reply = offline_smart_reply(prompt, st.session_state, mem)

    st.session_state.messages.append({"role": "sayuri", "text": reply})
    st.rerun()
