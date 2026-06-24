import os
import json
from datetime import datetime

import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv

# ---------- 1. Load API key from .env ----------
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.5-flash")

if not API_KEY:
    st.error("GEMINI_API_KEY not found in .env file")
    stop()

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel(MODEL_NAME)

# ---------- 2. Simple file-based health state ----------
STATE_FILE = "health_state.json"


def load_state():
    if not os.path.exists(STATE_FILE):
        return {"notes": []}
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {"notes": []}


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def add_health_note(text):
    state = load_state()
    state["notes"].append(
        {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "note": text,
        }
    )
    save_state(state)


def get_recent_notes(limit=10):
    state = load_state()
    return state["notes"][-limit:]


# ---------- 3. System prompt for home health assistant ----------
SYSTEM_PROMPT = """
You are a gentle, friendly HOME HEALTH COMPANION assistant.

Very important rules:
- You are NOT a doctor and do NOT give medical diagnosis.
- You only give general wellness tips (sleep, hydration, exercise, stress).
- For any serious symptom, pain, or emergency, you ALWAYS say:
  "I am not a doctor. Please contact a doctor or emergency services immediately."

Extra abilities:
- When the user talks about how they feel, respond kindly and ALSO suggest
  that their note can be saved (the main program handles saving).
- Keep answers short and simple so that older adults can understand easily.
"""


def chat_with_gemini(user_message: str, recent_notes_text: str = "") -> str:
    full_prompt = (
        SYSTEM_PROMPT
        + "\n\nHere are some recent health notes from the user:\n"
        + recent_notes_text
        + "\n\nNow answer the user's new question or message:\n"
        + user_message
    )

    response = model.generate_content(full_prompt)
    return getattr(response, "text", "").strip()


def format_notes_for_prompt(notes):
    if not notes:
        return "No previous notes."
    lines = []
    for n in notes:
        lines.append(f"- {n['timestamp']}: {n['note']}")
    return "\n".join(lines)


# ---------- 4. Streamlit app UI ----------
st.set_page_config(page_title="AI Home Health Assistant", page_icon="🏠")

st.title("🏠 AI Home Health Assistant")
st.markdown(
    "**I am not a doctor.** I give general wellness tips only. "
    "For serious symptoms, contact a doctor or emergency services."
)

# Sidebar: log notes and show recent notes
st.sidebar.title("Health Notes")

note_text = st.sidebar.text_area("How do you feel today?")
if st.sidebar.button("Save note"):
    if note_text.strip():
        add_health_note(note_text.strip())
        st.sidebar.success("Saved your health note.")
    else:
        st.sidebar.warning("Please type something before saving.")

st.sidebar.subheader("Recent notes")
notes = get_recent_notes(limit=10)
if not notes:
    st.sidebar.info("No notes yet.")
else:
    for n in notes:
        st.sidebar.markdown(f"**{n['timestamp']}**: {n['note']}")

# Main chat area
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Input for user message
user_msg = st.chat_input("Type your message...")

if user_msg:
    # Show user message
    st.session_state.chat_history.append({"role": "user", "content": user_msg})
    with st.chat_message("user"):
        st.markdown(user_msg)

    # Load recent notes for context
    recent = get_recent_notes(limit=5)
    notes_text = format_notes_for_prompt(recent)

    # Show thinking
    with st.chat_message("assistant"):
        st.markdown("Assistant is thinking...")

    try:
        reply = chat_with_gemini(user_msg, notes_text)
    except Exception as e:
        st.error(f"Error talking to Gemini: {e}")
        st.stop()

    # Replace thinking with real answer
    st.session_state.chat_history[-1] = st.session_state.chat_history[-1]  # no change
    # We need to replace the last message with the real assistant message
    # Actually, we should remove the temporary "thinking" and add real one
    with st.chat_message("assistant"):
        st.markdown(reply)

    # Add assistant reply to history (without the temporary thinking line)
    # We'll just add a new entry for the real reply
    st.session_state.chat_history.append({"role": "assistant", "content": reply})