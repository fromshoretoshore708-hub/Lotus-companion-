import hashlib
import json
import os
import random
import time
import streamlit as st

try:
    import google.generativeai as genai
except Exception:
    genai = None

SECRET_SALT = "lotus_sayuri_exclusive_gate_2026_x99"
MEMORY_FILE = "lotus_memory.json"

st.set_page_config(
    page_title="Lotus — Sayuri",
    page_icon="🪷",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Mobile-first dark UI + explicit st.chat_input contrast fix
st.markdown(
    """
<style>
    :root {
        --bg: #0d0714;
        --surface: rgba(34, 19, 52, 0.86);
        --surface-2: rgba(54, 29, 82, 0.9);
        --border: rgba(173, 118, 235, 0.28);
        --text: #f7f2fc;
        --muted: #c8b6de;
        --accent: #9b5cf6;
    }

    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background: radial-gradient(circle at top, #24113a 0%, var(--bg) 62%) !important;
        color: var(--text) !important;
    }

    .block-container {
        max-width: 460px !important;
        padding-top: 1rem !important;
        padding-bottom: calc(5.5rem + env(safe-area-inset-bottom)) !important;
        padding-left: 0.85rem !important;
        padding-right: 0.85rem !important;
    }

    /* Fix invisible text inside Streamlit's bottom chat box */
    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div,
    .stChatInputContainer,
    .stChatInputContainer > div {
        background-color: #1b0f29 !important;
        border-color: rgba(182, 128, 245, 0.45) !important;
        padding-bottom: env(safe-area-inset-bottom) !important;
    }
    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] input {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        caret-color: #e4b8ff !important;
        background-color: #1b0f29 !important;
        font-size: 16px !important; /* prevents iOS Safari auto-zoom */
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #b9a3d4 !important;
        -webkit-text-fill-color: #b9a3d4 !important;
        opacity: 1 !important;
    }
    [data-testid="stChatInput"] button {
        color: #f3e5ff !important;
    }

    /* Buttons & inputs */
    .stButton > button {
        min-height: 44px !important;
        border-radius: 14px !important;
        background: linear-gradient(135deg, #6930a8, #3d1b63) !important;
        color: #ffffff !important;
        border: 1px solid rgba(212, 168, 255, 0.35) !important;
        font-weight: 600 !important;
    }
    .stSelectbox div[data-baseweb="select"] > div,
    .stTextInput input {
        background-color: #1d102c !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border: 1px solid var(--border) !important;
        border-radius: 12px !important;
        font-size: 16px !important;
    }

    /* Glass header & pills */
    .lotus-header {
        display: flex; align-items: center; justify-content: space-between;
        padding: 14px 16px; border-radius: 20px;
        background: var(--surface); border: 1px solid var(--border);
        backdrop-filter: blur(12px); margin-bottom: 10px;
    }
    .lotus-title { font-size: 19px; font-weight: 700; color: #f6dcff; }
    .lotus-sub { font-size: 12px; color: var(--muted); }
    .pill-row { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
    .pill {
        font-size: 12px; padding: 5px 10px; border-radius: 999px;
        background: var(--surface-2); border: 1px solid var(--border); color: var(--text);
    }
    .bubble {
        padding: 11px 14px; border-radius: 16px; font-size: 14.5px;
        line-height: 1.45; margin-bottom: 9px; word-wrap: break-word;
    }
    .bubble-sayuri {
        background: rgba(63, 34, 94, 0.92); border: 1px solid rgba(196, 146, 255, 0.25);
        color: #f8f2ff; margin-right: 12%;
    }
    .bubble-user {
        background: linear-gradient(135deg, #7c3aed, #5b21b6);
        color: #ffffff; margin-left: 12%;
    }
    .lock-card {
        padding: 28px 20px; border-radius: 24px; text-align: center;
        background: var(--surface); border: 1px solid var(--border); margin-top: 24px;
    }
</style>
""",
    unsafe_allow_html=True,
)


def load_memory() -> dict:
    default = {
        "affection": 82,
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
    mem["affection"] = min(100, mem.get("affection", 82) + 1)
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
        f"Bond={mem.get('affection', 82)}%, Turns={mem.get('turns', 0)}, "
        f"TopTopics={top_topics}, FavDate={top_date}, FavOutfit={top_outfit}, RecentNotes={recent_notes}"
    )


def verify_key(provided_key: str) -> bool:
    today_str = time.strftime("%Y-%m-%d")
    expected = hashlib.sha256(f"{SECRET_SALT}-{today_str}".encode()).hexdigest()[:16]
    return provided_key == expected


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
        '<div class="lock-card"><div style="font-size:54px;">🪷</div>'
        '<h2 style="color:#f6dcff;margin:6px 0;">Lotus</h2>'
        '<p style="color:#c8b6de;">Enter today\'s passkey to unlock Sayuri.</p></div>',
        unsafe_allow_html=True,
    )
    key_input = st.text_input("Daily Passkey", type="password")
    if st.button("Unlock", use_container_width=True):
        if verify_key(key_input.strip()):
            st.session_state.authorized = True
            st.rerun()
        else:
            st.error("Invalid passkey.")
    st.stop()

# State & memory
mem = load_memory()
st.session_state.setdefault("outfit", "Lavender Cardigan")
st.session_state.setdefault("scenery", "Cozy Bedroom")
st.session_state.setdefault("expression", "Warm Smile")
st.session_state.setdefault("generated_img_bytes", None)
st.session_state.setdefault("generated_caption", "")
st.session_state.setdefault(
    "messages",
    [{"role": "sayuri", "text": "*She looks up with a soft smile.* Welcome back—how was your day?"}],
)

api_key = st.secrets.get("GEMINI_API_KEY")
chat_model_name = st.secrets.get("GEMINI_CHAT_MODEL", "gemini-3.8-flash")
image_model_name = st.secrets.get("GEMINI_IMAGE_MODEL", "")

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

st.markdown(
    f"""
    <div class="lotus-header">
        <div>
            <div class="lotus-title">🪷 Lotus — Sayuri</div>
            <div class="lotus-sub">Learned Bond: {mem.get('affection', 82)}% • {mem.get('turns', 0)} turns</div>
        </div>
        <span class="pill">{"AI Ready" if chat_model else "Quota-Safe Mode"}</span>
    </div>
    <div class="pill-row">
        <span class="pill">😊 {st.session_state.expression}</span>
        <span class="pill">👗 {st.session_state.outfit}</span>
        <span class="pill">📍 {st.session_state.scenery}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_live, tab_studio, tab_memory = st.tabs(["🎥 Live", "🎨 Expressions", "🧠 Memory"])

with tab_live:
    if st.session_state.generated_img_bytes is not None:
        st.image(st.session_state.generated_img_bytes, use_container_width=True, caption=st.session_state.generated_caption)
    else:
        img_path = pick_image_for_state(st.session_state.expression, st.session_state.outfit, st.session_state.scenery)
        if img_path:
            st.image(img_path, use_container_width=True, caption=f"{img_path} • {st.session_state.expression}")
        else:
            st.info("Upload a .jpg/.png photo to GitHub to display Sayuri.")

    c1, c2 = st.columns(2)
    with c1:
        outfit = st.selectbox(
            "Outfit",
            ["Lavender Cardigan", "Yellow Ribbed Sweater", "Summer Date Dress", "Casual Off-White Top"],
            key="outfit",
        )
    with c2:
        scenery = st.selectbox(
            "Scene",
            ["Cozy Bedroom", "Dining Room (Candlelit)", "Balcony (Starry Night)", "Living Room Sofa"],
            key="scenery",
        )

    d1, d2 = st.columns(2)
    with d1:
        if st.button("🕯️ Dinner Date", use_container_width=True):
            st.session_state.scenery = "Dining Room (Candlelit)"
            st.session_state.expression = "Playful Blush"
            st.session_state.generated_img_bytes = None
            update_learned_memory(mem, "candlelit dinner", st.session_state.outfit, st.session_state.scenery)
            st.rerun()
    with d2:
        if st.button("🌠 Stargazing", use_container_width=True):
            st.session_state.scenery = "Balcony (Starry Night)"
            st.session_state.expression = "Soft Gaze"
            st.session_state.generated_img_bytes = None
            update_learned_memory(mem, "stargazing", st.session_state.outfit, st.session_state.scenery)
            st.rerun()

with tab_studio:
    expression = st.selectbox(
        "Expression",
        ["Warm Smile", "Soft Gaze", "Playful Blush", "Thoughtful", "Sleepy & Cozy"],
        key="expression",
    )
    custom_prompt = st.text_input("Optional scene/pose detail", placeholder="e.g., holding a ceramic mug near window")

    if st.button("Use Local Matching Photo (Free)", use_container_width=True):
        st.session_state.generated_img_bytes = None
        st.rerun()

    if st.button("Generate AI Expression (Uses Quota)", use_container_width=True):
        if not api_key or not image_model_name or genai is None:
            st.warning("Set GEMINI_IMAGE_MODEL in Streamlit Secrets when your quota resets to enable on-demand AI images.")
        else:
            try:
                ref_path = pick_image_for_state(expression, st.session_state.outfit, st.session_state.scenery)
                parts = [
                    f"Keep Sayuri's identity consistent. Expression: {expression}. "
                    f"Outfit: {st.session_state.outfit}. Scene: {st.session_state.scenery}. {custom_prompt}"
                ]
                if ref_path:
                    with open(ref_path, "rb") as f:
                        parts.append({"mime_type": "image/jpeg", "data": f.read()})
                img_model = genai.GenerativeModel(image_model_name)
                resp = img_model.generate_content(parts)
                saved = False
                for cand in getattr(resp, "candidates", []) or []:
                    for part in getattr(getattr(cand, "content", None), "parts", []) or []:
                        inline = getattr(part, "inline_data", None)
                        if inline and getattr(inline, "data", None):
                            st.session_state.generated_img_bytes = inline.data
                            st.session_state.generated_caption = f"{expression} • {st.session_state.outfit}"
                            saved = True
                            break
                if not saved:
                    st.info("Model returned text instead of image bytes; keeping current photo.")
            except Exception as exc:
                st.error(f"Image generation error: {exc}")

with tab_memory:
    st.caption("Local preference & memory profile (persists across reruns; resets if Streamlit wipes ephemeral disk).")
    st.code(build_memory_summary(mem), language="text")
    if st.button("Reset Local Memory", use_container_width=True):
        if os.path.exists(MEMORY_FILE):
            os.remove(MEMORY_FILE)
        st.rerun()

st.markdown("#### 💬 Chat")
for m in st.session_state.messages[-16:]:
    cls = "bubble-sayuri" if m["role"] == "sayuri" else "bubble-user"
    st.markdown(f'<div class="bubble {cls}">{m["text"]}</div>', unsafe_allow_html=True)

prompt = st.chat_input("Message Sayuri...")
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
