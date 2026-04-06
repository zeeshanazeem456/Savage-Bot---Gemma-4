import streamlit as st
import ollama
import re
from datetime import datetime

st.set_page_config(page_title="SAVAGE", page_icon="🔥", layout="centered")

# ── State init ────────────────────────────────────────────────────────
if "messages"   not in st.session_state: st.session_state.messages   = []
if "theme"      not in st.session_state: st.session_state.theme      = "dark"

IS_DARK = st.session_state.theme == "dark"

# ── Theme tokens ──────────────────────────────────────────────────────
if IS_DARK:
    BG_BASE     = "#0b141a"
    BG_HEADER   = "#202c33"
    BG_BOT      = "#202c33"
    BG_USER     = "#005c4b"
    BG_INPUT    = "#2a3942"
    BORDER      = "#2a3942"
    TEXT        = "#e9edef"
    MUTED       = "#8696a0"
    DATE_BG     = "#182229"
else:
    BG_BASE     = "#eae6df"
    BG_HEADER   = "#008069"
    BG_BOT      = "#ffffff"
    BG_USER     = "#d9fdd3"
    BG_INPUT    = "#ffffff"
    BORDER      = "#d1d7db"
    TEXT        = "#111b21"
    MUTED       = "#667781"
    DATE_BG     = "#d1f0cf"

# ── CSS ───────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap');

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

.stApp {{
    background-color: {BG_BASE} !important;
    font-family: 'Space Grotesk', sans-serif !important;
    color: {TEXT} !important;
}}

header[data-testid="stHeader"], footer,
.stDeployButton, [data-testid="stDecoration"],
[data-testid="stToolbar"], #MainMenu {{
    display: none !important;
}}

/* push content below fixed header and above fixed input */
.block-container {{
    max-width: 720px !important;
    margin: 0 auto !important;
    padding: 72px 0 80px 0 !important;
}}

/* ── FIXED HEADER ── */
.sv-header {{
    position: fixed;
    top: 0; left: 50%;
    transform: translateX(-50%);
    width: 100%; max-width: 720px;
    z-index: 9999;
    background: {BG_HEADER};
    padding: 10px 16px;
    display: flex; align-items: center; gap: 12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.35);
}}
.sv-logo {{
    width: 38px; height: 38px; border-radius: 50%;
    background: linear-gradient(135deg, #ff6b35, #c9390a);
    display: flex; align-items: center; justify-content: center;
    font-size: 19px; flex-shrink: 0;
}}
.sv-name  {{ font-size: 15px; font-weight: 600; color: #fff; line-height: 1.2; }}
.sv-sub   {{ font-size: 11px; color: rgba(255,255,255,0.55); letter-spacing: 0.5px; }}
.sv-gap   {{ flex: 1; }}
.sv-online {{
    display: flex; align-items: center; gap: 5px;
    font-size: 12px; color: rgba(255,255,255,0.65);
    font-family: 'JetBrains Mono', monospace;
}}
.sv-dot {{
    width: 7px; height: 7px; background: #4ade80;
    border-radius: 50%; animation: blink 2s ease-in-out infinite;
}}
@keyframes blink {{
    0%,100% {{ opacity:1; }} 50% {{ opacity:0.3; }}
}}
.sv-hbtn {{
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.2);
    color: rgba(255,255,255,0.9);
    border-radius: 7px; cursor: pointer;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px; letter-spacing: 0.8px;
    padding: 5px 11px; white-space: nowrap;
    text-transform: uppercase;
    transition: background 0.15s;
}}
.sv-hbtn:hover {{ background: rgba(255,255,255,0.22); }}

/* ── MESSAGES ── */
.sv-area {{ padding: 6px 16px; }}

.sv-date {{ text-align:center; margin: 8px 0 12px; }}
.sv-date span {{
    background: {DATE_BG}; color: {MUTED};
    border-radius: 7px; padding: 3px 10px;
    font-size: 11px; font-family: 'JetBrains Mono', monospace;
}}

.sv-row {{
    display: flex; width: 100%;
    margin-bottom: 4px;
    animation: pop 0.18s ease both;
}}
@keyframes pop {{
    from {{ opacity:0; transform:translateY(5px); }}
    to   {{ opacity:1; transform:translateY(0); }}
}}
.sv-row.user {{ justify-content: flex-end; }}
.sv-row.bot  {{ justify-content: flex-start; }}

.sv-wrap {{
    display: flex; flex-direction: column; max-width: 72%;
}}
.sv-row.user .sv-wrap {{ align-items: flex-end; }}
.sv-row.bot  .sv-wrap {{ align-items: flex-start; }}

.sv-lbl {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px; font-weight: 600;
    letter-spacing: 1px; text-transform: uppercase;
    color: {MUTED}; margin-bottom: 2px; padding: 0 3px;
}}

.sv-bubble {{
    padding: 7px 12px 5px;
    font-size: 14.5px; line-height: 1.6;
    color: {TEXT}; word-break: break-word;
    position: relative; max-width: 100%;
    box-shadow: 0 1px 2px rgba(0,0,0,0.2);
}}
.sv-bubble.user {{
    background: {BG_USER};
    border-radius: 8px 0 8px 8px;
}}
.sv-bubble.user::after {{
    content:''; position:absolute; top:0; right:-7px;
    border-left: 8px solid {BG_USER};
    border-bottom: 8px solid transparent;
    width:0; height:0;
}}
.sv-bubble.bot {{
    background: {BG_BOT};
    border-radius: 0 8px 8px 8px;
}}
.sv-bubble.bot::after {{
    content:''; position:absolute; top:0; left:-7px;
    border-right: 8px solid {BG_BOT};
    border-bottom: 8px solid transparent;
    width:0; height:0;
}}

.sv-time {{
    font-size: 10.5px; color: {MUTED};
    font-family: 'JetBrains Mono', monospace;
    text-align: right; margin-top: 3px; padding: 0 2px;
}}

/* ── TYPING DOTS ── */
.sv-typing {{
    display:flex; align-items:center; gap:5px;
    padding: 11px 14px;
    background: {BG_BOT};
    border-radius: 0 8px 8px 8px;
    box-shadow: 0 1px 2px rgba(0,0,0,0.2);
    position:relative; width:fit-content;
}}
.sv-typing::after {{
    content:''; position:absolute; top:0; left:-7px;
    border-right: 8px solid {BG_BOT};
    border-bottom: 8px solid transparent;
    width:0; height:0;
}}
.sv-td {{
    width:7px; height:7px; background:{MUTED};
    border-radius:50%; animation:ty 1.1s ease-in-out infinite;
}}
.sv-td:nth-child(2) {{ animation-delay:.18s; }}
.sv-td:nth-child(3) {{ animation-delay:.36s; }}
@keyframes ty {{
    0%,60%,100% {{ transform:translateY(0); opacity:.35; }}
    30% {{ transform:translateY(-4px); opacity:1; }}
}}

/* ── EMPTY STATE ── */
.sv-empty {{
    text-align:center; padding:80px 20px; color:{MUTED};
}}
.sv-empty-icon {{ font-size:46px; display:block; margin-bottom:14px; }}
.sv-empty-title {{
    font-family:'JetBrains Mono',monospace;
    font-size:13px; letter-spacing:3px;
    text-transform:uppercase; color:{MUTED}; margin-bottom:6px;
}}
.sv-empty-sub {{ font-size:13px; line-height:1.6; }}

/* ── INPUT ── */
[data-testid="stChatInput"] > div {{
    background: {BG_INPUT} !important;
    border: 1px solid {BORDER} !important;
    border-radius: 22px !important;
    box-shadow: none !important;
}}
[data-testid="stChatInput"] > div:focus-within {{
    border-color: {MUTED} !important;
    box-shadow: none !important;
}}
[data-testid="stChatInput"] textarea {{
    color: {TEXT} !important;
    font-size: 14px !important;
    background: transparent !important;
    min-height: 44px !important;
    max-height: 44px !important;
}}
[data-testid="stChatInput"] textarea::placeholder {{
    color: {MUTED} !important; font-size: 13px !important;
}}

/* ── REAL STREAMLIT BUTTONS styled to match header ── */
.stButton > button {{
    background: rgba(255,255,255,0.12) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    color: rgba(255,255,255,0.9) !important;
    border-radius: 7px !important;
    font-family: "JetBrains Mono", monospace !important;
    font-size: 11px !important;
    letter-spacing: 0.8px !important;
    padding: 5px 11px !important;
    text-transform: uppercase !important;
    transition: background 0.15s !important;
    white-space: nowrap !important;
    height: auto !important;
    line-height: 1.4 !important;
    box-shadow: none !important;
}}
.stButton > button:hover {{
    background: rgba(255,255,255,0.22) !important;
    border-color: rgba(255,255,255,0.35) !important;
    color: #fff !important;
    box-shadow: none !important;
    transform: none !important;
}}

::-webkit-scrollbar {{ width: 4px; }}
::-webkit-scrollbar-thumb {{ background: {BORDER}; border-radius: 4px; }}
</style>
""", unsafe_allow_html=True)


# ── Header: left info + right buttons all in one row ─────────────────
theme_label = "☀ Light" if IS_DARK else "◑ Dark"

# The header info (logo + name) as HTML
st.markdown(f"""
<div class="sv-header">
    <div class="sv-logo">🔥</div>
    <div>
        <div class="sv-name">Savage</div>
        <div class="sv-sub"><span style="display:inline-flex;align-items:center;gap:5px;"><span style="width:6px;height:6px;background:#4ade80;border-radius:50%;display:inline-block;"></span>online &nbsp;·&nbsp; gemma4 · no filter</span></div>
    </div>
</div>
""", unsafe_allow_html=True)

# Real Streamlit buttons overlaid on the right side of the header
# using fixed positioning so they sit inside the header bar
btn_col1, btn_col2 = st.columns([1, 1])
with btn_col1:
    if st.button(theme_label, key="theme_btn"):
        st.session_state.theme = "light" if IS_DARK else "dark"
        st.rerun()
with btn_col2:
    if st.button("✕ Wipe", key="clear_btn"):
        st.session_state.messages = []
        st.rerun()

# Push those buttons up into the header via CSS
st.markdown("""
<style>
[data-testid="stHorizontalBlock"]:first-of-type {
    position: fixed !important;
    top: 9px !important;
    right: 16px !important;
    z-index: 10000 !important;
    width: auto !important;
    gap: 6px !important;
    background: transparent !important;
    padding: 0 !important;
    margin: 0 !important;
}
[data-testid="stHorizontalBlock"]:first-of-type > div {
    width: auto !important;
    flex: none !important;
    min-width: 0 !important;
}
</style>
""", unsafe_allow_html=True)


# ── Helper to render a single message bubble ──────────────────────────
def render_bubble(role, content, ts, stream_cursor=False):
    side = "user" if role == "user" else "bot"
    lbl  = "You"   if role == "user" else "Savage"
    cur  = '<span style="opacity:.4">▌</span>' if stream_cursor else ""
    time_row = f'<div class="sv-time">{ts}</div>' if ts and not stream_cursor else ""
    return f"""
    <div class="sv-row {side}">
        <div class="sv-wrap">
            <div class="sv-lbl">{lbl}</div>
            <div class="sv-bubble {side}">{content}{cur}{time_row}</div>
        </div>
    </div>"""


# ── Chat history ──────────────────────────────────────────────────────
st.markdown('<div class="sv-area">', unsafe_allow_html=True)

if not st.session_state.messages:
    st.markdown("""
    <div class="sv-empty">
        <span class="sv-empty-icon">🔥</span>
        <div class="sv-empty-title">Say something bold</div>
        <div class="sv-empty-sub">savage is listening.<br>no sugar-coating. no apologies.</div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown('<div class="sv-date"><span>Today</span></div>', unsafe_allow_html=True)
    for msg in st.session_state.messages:
        st.markdown(
            render_bubble(msg["role"], msg["content"], msg.get("time", "")),
            unsafe_allow_html=True
        )

st.markdown('</div>', unsafe_allow_html=True)


# ── Input & streaming ─────────────────────────────────────────────────
if prompt := st.chat_input("kya bakwas karni hai ab?"):
    now = datetime.now().strftime("%H:%M")

    # Save user message
    st.session_state.messages.append({"role": "user", "content": prompt, "time": now})

    # Show user bubble
    st.markdown(
        '<div class="sv-area">' +
        render_bubble("user", prompt, now) +
        '</div>',
        unsafe_allow_html=True
    )

    # Typing indicator
    response_slot = st.empty()
    response_slot.markdown(f"""
    <div class="sv-area">
    <div class="sv-row bot">
        <div class="sv-wrap">
            <div class="sv-lbl">Savage</div>
            <div class="sv-typing">
                <div class="sv-td"></div>
                <div class="sv-td"></div>
                <div class="sv-td"></div>
            </div>
        </div>
    </div>
    </div>
    """, unsafe_allow_html=True)

    # Stream response
    full_res = ""
    for chunk in ollama.chat(
        model="savage-gemma",
        messages=[{"role": m["role"], "content": m["content"]} for m in st.session_state.messages],
        stream=True,
    ):
        full_res += chunk["message"]["content"]
        clean = re.sub(r"(?s)Thinking Process:.*?\.\.\.done thinking\.\n*", "", full_res).strip()
        if clean:
            response_slot.markdown(
                '<div class="sv-area">' +
                render_bubble("assistant", clean, "", stream_cursor=True) +
                '</div>',
                unsafe_allow_html=True
            )

    # Final message
    final = re.sub(r"(?s)Thinking Process:.*?\.\.\.done thinking\.\n*", "", full_res).strip()
    response_slot.markdown(
        '<div class="sv-area">' +
        render_bubble("assistant", final, now) +
        '</div>',
        unsafe_allow_html=True
    )

    # Save to history and rerun so history renders cleanly
    st.session_state.messages.append({"role": "assistant", "content": final, "time": now})
    st.rerun()